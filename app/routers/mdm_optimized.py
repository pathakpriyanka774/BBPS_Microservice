"""
Optimized async MDM (Master Data Management) API endpoints.
Uses async PostgreSQL, caching, and optimized queries.
"""

import logging
from typing import List, Optional
import xml.etree.ElementTree as ET
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel

from app.core.database import get_db
from app.core.cache import cached, cache
from app.models.optimized_models import Biller, BillerMDM
from app.services.bbps_api_service_async import async_bbps_api_service
from app.exceptions import BBPSException
from app.utils.utils import xml_to_dict, parse_xml

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/mdm", tags=["MDM - Optimized"])


# Request schemas
class SingleBillerMDMRequest(BaseModel):
    """Request schema for single biller MDM."""
    biller_id: str


class MultipleBillerMDMRequest(BaseModel):
    """Request schema for multiple billers MDM."""
    biller_ids: List[str]


class CategoryMDMRequest(BaseModel):
    """Request schema for category-wise MDM update."""
    category: str


@router.post("/fetch/single")
async def fetch_single_biller_mdm(
    request: SingleBillerMDMRequest,
    db: AsyncSession = Depends(get_db),
    store_in_db: bool = True,
):
    """
    Fetch MDM for a single biller from BBPS API (async optimized).

    Performance:
    - Async HTTP request to BBPS API
    - Optimized database upsert
    - Response caching support
    """
    logger.info(f"Fetching MDM for biller: {request.biller_id}")
    try:
        # Async fetch from BBPS API
        response = await async_bbps_api_service.get_biller_mdm([request.biller_id])

        if not response:
            raise HTTPException(status_code=500, detail="Failed to fetch MDM from BBPS API")

        # Parse response
        root = ET.fromstring(response)
        response_code = root.find("responseCode")

        if response_code is None or response_code.text != "000":
            error_msg = "Invalid response from BBPS API"
            if response_code is not None:
                error_msg = f"BBPS API returned code: {response_code.text}"
            raise HTTPException(status_code=400, detail=error_msg)

        # Extract biller data
        biller_element = root.find("biller")
        if biller_element is None:
            raise HTTPException(status_code=404, detail="Biller not found in BBPS response")

        blr_id = biller_element.find("billerId").text
        category = biller_element.find("billerCategory").text
        mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')

        # Store in database if requested
        if store_in_db:
            await _store_mdm_async(db, blr_id, category, mdm_xml)
            # Invalidate cache
            await cache.delete(f"biller_mdm:{blr_id}")

        return {
            "success": True,
            "biller_id": blr_id,
            "category": category,
            "data": xml_to_dict(biller_element),
            "stored_in_db": store_in_db
        }

    except BBPSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching MDM: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch/multiple")
async def fetch_multiple_billers_mdm(
    request: MultipleBillerMDMRequest,
    db: AsyncSession = Depends(get_db),
    store_in_db: bool = True,
):
    """
    Fetch MDM for multiple billers from BBPS API (async optimized).

    Performance:
    - Single async HTTP request for multiple billers
    - Batch database upsert
    - Bulk cache invalidation
    """
    logger.info(f"Fetching MDM for {len(request.biller_ids)} billers")
    try:
        # Async fetch from BBPS API
        response = await async_bbps_api_service.get_biller_mdm(request.biller_ids)

        if not response:
            raise HTTPException(status_code=500, detail="Failed to fetch MDM from BBPS API")

        # Parse response
        root = ET.fromstring(response)
        response_code = root.find("responseCode")

        if response_code is None or response_code.text != "000":
            error_msg = "Invalid response from BBPS API"
            if response_code is not None:
                error_msg = f"BBPS API returned code: {response_code.text}"
            raise HTTPException(status_code=400, detail=error_msg)

        # Extract all billers
        billers_data = root.findall("biller")
        results = []
        stored_ids = []

        for biller_element in billers_data:
            blr_id = biller_element.find("billerId").text
            category = biller_element.find("billerCategory").text
            mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')

            # Store in database if requested
            if store_in_db:
                await _store_mdm_async(db, blr_id, category, mdm_xml)
                stored_ids.append(blr_id)

            results.append({
                "biller_id": blr_id,
                "category": category,
                "status": "success"
            })

        # Bulk cache invalidation
        if stored_ids:
            for blr_id in stored_ids:
                await cache.delete(f"biller_mdm:{blr_id}")

        return {
            "success": True,
            "total_requested": len(request.biller_ids),
            "total_fetched": len(results),
            "stored_in_db": len(stored_ids) if store_in_db else 0,
            "results": results
        }

    except BBPSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching MDM for multiple billers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch/by-category")
async def fetch_mdm_by_category(
    request: CategoryMDMRequest,
    db: AsyncSession = Depends(get_db),
    store_in_db: bool = True,
    batch_size: int = Query(50, ge=10, le=100),
):
    """
    Fetch MDM for all billers in a category (async optimized with batching).

    Performance:
    - Async database query for billers
    - Batched async HTTP requests
    - Parallel processing where possible
    """
    logger.info(f"Fetching MDM for category: {request.category}")
    try:
        # Async get all billers in category
        query = select(Biller.blr_id).where(Biller.blr_category_name == request.category)
        result = await db.execute(query)
        biller_ids = [row[0] for row in result.all()]

        if not biller_ids:
            raise HTTPException(status_code=404, detail=f"No billers found for category: {request.category}")

        total_billers = len(biller_ids)
        total_stored = 0
        all_results = []
        failed_billers = []

        # Process in batches
        for i in range(0, total_billers, batch_size):
            batch = biller_ids[i:i + batch_size]
            batch_num = i // batch_size + 1
            logger.info(f"Processing batch {batch_num}: {len(batch)} billers")

            try:
                response = await async_bbps_api_service.get_biller_mdm(batch)

                if response:
                    root = ET.fromstring(response)
                    response_code = root.find("responseCode")

                    if response_code is not None and response_code.text == "000":
                        billers_data = root.findall("biller")

                        for biller_element in billers_data:
                            blr_id = biller_element.find("billerId").text
                            category = biller_element.find("billerCategory").text
                            mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')

                            if store_in_db:
                                await _store_mdm_async(db, blr_id, category, mdm_xml)
                                total_stored += 1

                            all_results.append({
                                "biller_id": blr_id,
                                "category": category,
                                "status": "success"
                            })
                    else:
                        failed_billers.extend(batch)
                else:
                    failed_billers.extend(batch)

            except Exception as e:
                logger.error(f"Error processing batch {batch_num}: {e}")
                failed_billers.extend(batch)

        return {
            "success": True,
            "category": request.category,
            "total_billers": total_billers,
            "total_fetched": len(all_results),
            "stored_in_db": total_stored if store_in_db else 0,
            "failed_count": len(failed_billers),
            "results": all_results
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching MDM by category: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch/from-excel")
async def fetch_mdm_from_excel(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    store_in_db: bool = True,
    batch_size: int = Query(50, ge=10, le=100),
    biller_id_column: str = Query("blr_id"),
):
    """
    Fetch MDM for all billers from Excel file (async optimized).

    Performance:
    - Async file reading
    - Batched async HTTP requests
    - Progress tracking
    """
    import pandas as pd

    logger.info(f"Fetching MDM from Excel file: {file.filename}")

    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")

    try:
        # Read Excel file
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents))

        if biller_id_column not in df.columns:
            raise HTTPException(
                status_code=400,
                detail=f"Column '{biller_id_column}' not found. Available: {list(df.columns)}"
            )

        biller_ids = df[biller_id_column].dropna().astype(str).tolist()
        total_billers = len(biller_ids)

        if total_billers == 0:
            raise HTTPException(status_code=400, detail="No biller IDs found in Excel file")

        total_stored = 0
        total_fetched = 0
        failed_billers = []

        # Process in batches
        for i in range(0, total_billers, batch_size):
            batch = biller_ids[i:i + batch_size]
            batch_num = i // batch_size + 1
            logger.info(f"Processing batch {batch_num}/{(total_billers + batch_size - 1) // batch_size}")

            try:
                response = await async_bbps_api_service.get_biller_mdm(batch)

                if response:
                    root = ET.fromstring(response)
                    response_code = root.find("responseCode")

                    if response_code is not None and response_code.text == "000":
                        billers_data = root.findall("biller")

                        for biller_element in billers_data:
                            blr_id = biller_element.find("billerId").text
                            category = biller_element.find("billerCategory").text
                            mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')

                            if store_in_db:
                                await _store_mdm_async(db, blr_id, category, mdm_xml)
                                total_stored += 1

                            total_fetched += 1
                    else:
                        failed_billers.extend(batch)
                else:
                    failed_billers.extend(batch)

            except Exception as e:
                logger.error(f"Error processing batch {batch_num}: {e}")
                failed_billers.extend(batch)

        return {
            "success": True,
            "filename": file.filename,
            "total_billers_in_file": total_billers,
            "total_fetched": total_fetched,
            "stored_in_db": total_stored if store_in_db else 0,
            "failed_count": len(failed_billers),
            "failed_billers": failed_billers[:50] if failed_billers else []
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing Excel file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stored/{biller_id}")
@cached(key_prefix="mdm_stored", expire=3600)
async def get_stored_mdm(
    biller_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get stored MDM for a biller (async with caching).

    Performance:
    - Cached for 1 hour
    - Index lookup on blr_id
    """
    logger.info(f"Getting stored MDM for biller: {biller_id}")
    try:
        query = select(BillerMDM).where(BillerMDM.blr_id == biller_id)
        result = await db.execute(query)
        mdm_entry = result.scalar_one_or_none()

        if not mdm_entry:
            raise HTTPException(status_code=404, detail=f"MDM not found for biller: {biller_id}")

        return {
            "success": True,
            "biller_id": mdm_entry.blr_id,
            "category": mdm_entry.category,
            "data": xml_to_dict(parse_xml(mdm_entry.mdm_xml)),
            "created_at": mdm_entry.created_at.isoformat() if mdm_entry.created_at else None,
            "updated_at": mdm_entry.updated_at.isoformat() if mdm_entry.updated_at else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stored MDM: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stored/by-category/{category}")
@cached(key_prefix="mdm_by_category", expire=300)
async def get_stored_mdm_by_category(
    category: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Get stored MDM entries for a category (async with pagination).

    Performance:
    - Cached for 5 minutes
    - Uses index on category
    - Optimized pagination
    """
    logger.info(f"Getting stored MDM for category: {category}")
    try:
        # Count query
        count_query = select(func.count(BillerMDM.id)).where(BillerMDM.category == category)
        count_result = await db.execute(count_query)
        total = count_result.scalar()

        # Data query with pagination
        query = (
            select(BillerMDM)
            .where(BillerMDM.category == category)
            .order_by(BillerMDM.blr_id)
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        mdm_entries = result.scalars().all()

        return {
            "success": True,
            "category": category,
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": [
                {
                    "biller_id": entry.blr_id,
                    "category": entry.category,
                    "updated_at": entry.updated_at.isoformat() if entry.updated_at else None
                }
                for entry in mdm_entries
            ]
        }

    except Exception as e:
        logger.error(f"Error getting stored MDM by category: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
@cached(key_prefix="mdm_stats", expire=300)
async def get_mdm_stats(db: AsyncSession = Depends(get_db)):
    """
    Get MDM statistics (async with aggregations).

    Performance:
    - Cached for 5 minutes
    - Uses optimized COUNT queries
    """
    logger.info("Getting MDM statistics")

    # Total MDM entries
    total_query = select(func.count(BillerMDM.id))
    total_result = await db.execute(total_query)
    total = total_result.scalar()

    # MDM by category
    category_query = (
        select(BillerMDM.category, func.count(BillerMDM.id).label("count"))
        .group_by(BillerMDM.category)
        .order_by(func.count(BillerMDM.id).desc())
    )
    category_result = await db.execute(category_query)
    categories = category_result.all()

    return {
        "total_mdm_entries": total,
        "by_category": [
            {"category": cat, "count": count}
            for cat, count in categories
        ]
    }


async def _store_mdm_async(
    db: AsyncSession,
    blr_id: str,
    category: str,
    mdm_xml: str
) -> None:
    """Store or update MDM data in database (async optimized)."""
    try:
        # Check if exists
        query = select(BillerMDM).where(BillerMDM.blr_id == blr_id)
        result = await db.execute(query)
        mdm_entry = result.scalar_one_or_none()

        if mdm_entry:
            mdm_entry.category = category
            mdm_entry.mdm_xml = mdm_xml
        else:
            mdm_entry = BillerMDM(
                blr_id=blr_id,
                category=category,
                mdm_xml=mdm_xml
            )
            db.add(mdm_entry)

        await db.commit()
        logger.debug(f"MDM stored for biller: {blr_id}")

    except Exception as e:
        await db.rollback()
        logger.error(f"Error storing MDM for biller {blr_id}: {e}")
        raise
