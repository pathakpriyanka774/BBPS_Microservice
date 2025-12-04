# """
# Optimized biller endpoints with async PostgreSQL and fast queries.
# Uses proper indexing, eager loading, and query optimization.

# PERFORMANCE OPTIMIZATION TECHNIQUES:
# =====================================

# 1. DATABASE INDEXING:
#    - Primary key index on blr_id (O(1) lookups)
#    - Index on blr_name (ix_biller_name_search)
#    - Composite index on (blr_category_name, blr_name)
#    - All searches leverage these indexes for instant results

# 2. QUERY OPTIMIZATION:
#    - Prefix matching (ILIKE 'term%') uses indexes
#    - Direct primary key lookups for exact ID matches
#    - Composite index usage for category + name queries
#    - Limited result sets (LIMIT) for faster response times

# 3. CACHING STRATEGY:
#    - Redis/in-memory caching for frequent queries
#    - Autocomplete cached for 5 minutes
#    - Category lists cached for 10 minutes
#    - Exact ID lookups cached for 10 minutes
#    - Full biller lists cached for 5 minutes

# 4. ASYNC OPERATIONS:
#    - AsyncSession for non-blocking database queries
#    - Multiple concurrent requests handled efficiently
#    - Better resource utilization

# 5. SEARCH MODES FOR DIFFERENT USE CASES:
#    - Exact ID lookup: O(1) - Fastest (primary key)
#    - Autocomplete: Prefix match with small LIMIT - Sub-100ms
#    - Fast search: Field-specific or universal - Sub-200ms
#    - Bulk search: Multiple IDs in single query - Optimized batch

# ADDITIONAL OPTIMIZATION RECOMMENDATIONS:
# ========================================

# For PostgreSQL Full-Text Search (even faster for name searches):
# ```sql
# -- Add GIN index for full-text search
# CREATE INDEX idx_biller_name_gin ON billers USING gin(to_tsvector('english', blr_name));

# -- Add trigram index for fuzzy matching
# CREATE EXTENSION IF NOT EXISTS pg_trgm;
# CREATE INDEX idx_biller_name_trgm ON billers USING gin(blr_name gin_trgm_ops);
# ```

# For monitoring query performance:
# ```sql
# -- Enable query logging
# SET log_min_duration_statement = 100;  -- Log queries > 100ms

# -- Analyze query plans
# EXPLAIN ANALYZE SELECT * FROM billers WHERE blr_name ILIKE 'Elect%';
# ```
# """

# import logging
# import xml.etree.ElementTree as ET

# from typing import List, Optional
# from fastapi import APIRouter, Depends, HTTPException, Query, Body
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select, func, or_
# from sqlalchemy.orm import selectinload

# from app.core.database import get_db
# from app.core.cache import cached
# from app.models.optimized_models import Biller, BillerMDM,BillerConfiguration
# from app.schemas import schemas
# from app.exceptions import BillerNotFoundException
# from app.core.auth import get_current_client
# from app.schemas.biller_schemas import BillerInfoForUIResponse
# logger = logging.getLogger(__name__)

# # router = APIRouter(prefix="/billers", tags=["Billers - Optimized"])
# router=APIRouter(prefix="/billers",
#     tags=["Billers - Optimized"],
#     # dependencies=[Depends(get_current_client)]
#     )  # <---- PROTECT ALL ROUTES


# def parse_input_params_xml(xml_string: str) -> List[dict]:
#     """Parse biller input parameters from XML to list of dicts."""
#     if not xml_string or not xml_string.strip():
#         return []

#     try:
#         root = ET.fromstring(xml_string.strip())
#         params = []

#         for param_info in root.findall('.//paramInfo'):
#             param = {
#                 "paramName": param_info.findtext('paramName', ''),
#                 "dataType": param_info.findtext('dataType', ''),
#                 "isOptional": param_info.findtext('isOptional', 'false').lower() == 'true',
#                 "minLength": int(param_info.findtext('minLength', '0')) if param_info.findtext('minLength') else None,
#                 "maxLength": int(param_info.findtext('maxLength', '0')) if param_info.findtext('maxLength') else None,
#                 "regEx": param_info.findtext('regEx', ''),
#                 "visibility": param_info.findtext('visibility', 'true').lower() == 'true'
#             }
#             params.append(param)

#         return params
#     except Exception as e:
#         logger.error(f"Error parsing input params XML: {e}")
#         return []


# def parse_payment_channels_xml(xml_string: str) -> List[dict]:
#     """Parse biller payment channels from XML to list of dicts."""
#     if not xml_string or not xml_string.strip():
#         return []

#     try:
#         root = ET.fromstring(xml_string.strip())
#         channels = []

#         for channel_info in root.findall('.//paymentChannelInfo'):
#             channel = {
#                 "paymentChannelName": channel_info.findtext('paymentChannelName', ''),
#                 "minAmount": float(channel_info.findtext('minAmount', '0')) / 100 if channel_info.findtext('minAmount') else None,
#                 "maxAmount": float(channel_info.findtext('maxAmount', '0')) / 100 if channel_info.findtext('maxAmount') else None
#             }
#             channels.append(channel)

#         return channels
#     except Exception as e:
#         logger.error(f"Error parsing payment channels XML: {e}")
#         return []


# def parse_payment_modes_xml(xml_string: str) -> List[dict]:
#     """Parse biller payment modes from XML to list of dicts."""
#     if not xml_string or not xml_string.strip():
#         return []

#     try:
#         root = ET.fromstring(xml_string.strip())
#         modes = []

#         for mode_info in root.findall('.//paymentModeInfo'):
#             mode = {
#                 "paymentMode": mode_info.findtext('paymentMode', ''),
#                 "minAmount": float(mode_info.findtext('minAmount', '0')) / 100 if mode_info.findtext('minAmount') else None,
#                 "maxAmount": float(mode_info.findtext('maxAmount', '0')) / 100 if mode_info.findtext('maxAmount') else None
#             }
#             modes.append(mode)

#         return modes
#     except Exception as e:
#         logger.error(f"Error parsing payment modes XML: {e}")
#         return []

# @router.get("/", response_model=List[dict])
# @cached(key_prefix="all_billers", expire=300)  # Cache for 5 minutes
# async def get_all_billers(
#     skip: int = Query(0, ge=0),
#     limit: int = Query(100, ge=1, le=1000),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get all billers with pagination (optimized async query).

#     Performance optimizations:
#     - Uses limit/offset for pagination
#     - Cached for 5 minutes
#     - Index on blr_name for sorting
#     """
#     logger.info(f"Fetching billers (skip={skip}, limit={limit})")

#     # Optimized query with ordering
#     query = (
#         select(Biller)
#         .order_by(Biller.blr_category_name, Biller.blr_name)
#         .offset(skip)
#         .limit(limit)
#     )

#     result = await db.execute(query)
#     billers = result.scalars().all()

#     return [
#         {
#             "blr_id": b.blr_id,
#             "blr_name": b.blr_name,
#             "blr_category_name": b.blr_category_name,
#             "blr_coverage": b.blr_coverage,
#         }
#         for b in billers
#     ]


# @router.get("/count")
# @cached(key_prefix="billers_count", expire=600)  # Cache for 10 minutes
# async def get_billers_count(
#     category: Optional[str] = None,
#     db: AsyncSession = Depends(get_db),
# ):
#     """Get total count of billers (fast count query)."""
#     query = select(func.count(Biller.blr_id))

#     if category:
#         query = query.where(Biller.blr_category_name == category)

#     result = await db.execute(query)
#     count = result.scalar()

#     return {"count": count}


# @router.post("/info")
# async def get_biller_info(
#     biller: schemas.GetBillerInfoInput,
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get specific biller by ID (optimized with primary key lookup).

#     Performance: O(1) lookup using primary key index.
#     """
#     logger.info(f"Fetching biller info for ID: {biller.billerid}")

#     # Direct primary key lookup (fastest)
#     query = select(Biller).where(Biller.blr_id == biller.billerid)
#     result = await db.execute(query)
#     biller_obj = result.scalar_one_or_none()

#     if not biller_obj:
#         raise HTTPException(status_code=404, detail=f"Biller {biller.billerid} not found")

#     return {
#         "blr_id": biller_obj.blr_id,
#         "blr_name": biller_obj.blr_name,
#         "blr_category_name": biller_obj.blr_category_name,
#         "blr_coverage": biller_obj.blr_coverage,
#     }


# @router.get("/by-category/")
# @cached(key_prefix="billers_by_category", expire=300)
# async def get_billers_by_category(
#     category: str,
#     skip: int = Query(0, ge=0),
#     limit: int = Query(100, ge=1, le=1000),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get billers by category (optimized with index scan).

#     Performance: Uses composite index on (category, name).
#     """
#     logger.info(f"Fetching billers for category: {category}")

#     # Uses ix_biller_category_name composite index
#     query = (
#         select(Biller)
#         .where(Biller.blr_category_name == category)
#         .order_by(Biller.blr_name)
#         .offset(skip)
#         .limit(limit)
#     )

#     result = await db.execute(query)
#     billers = result.scalars().all()

#     return [
#         {
#             "blr_id": b.blr_id,
#             "blr_name": b.blr_name,
#             "blr_category_name": b.blr_category_name,
#             "blr_coverage": b.blr_coverage,
#         }
#         for b in billers
#     ]


# @router.get("/categories/")
# @cached(key_prefix="biller_categories", expire=600)  # Cache for 10 minutes
# async def get_biller_categories(db: AsyncSession = Depends(get_db)):
#     """
#     Get all distinct categories (optimized distinct query).

#     Performance: Uses index on blr_category_name.
#     """
#     logger.info("Fetching all biller categories")

#     # Optimized distinct query
#     query = select(Biller.blr_category_name).distinct().order_by(Biller.blr_category_name)

#     result = await db.execute(query)
#     categories = result.scalars().all()

#     return list(categories)


# @router.get("/search/fast")
# async def fast_search_billers(
#     q: str = Query(..., min_length=1, description="Search query"),
#     search_field: Optional[str] = Query(None, description="Specific field to search: 'id', 'name', 'alias', 'category', 'coverage', or leave empty for universal"),
#     category: Optional[str] = Query(None, description="Filter by category"),
#     skip: int = Query(0, ge=0),
#     limit: int = Query(50, ge=1, le=500),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Ultra-fast biller search with multiple modes.

#     **Search Modes:**
#     - **Universal Search** (no search_field): Searches across ID, name, alias, category
#     - **ID Search** (search_field='id'): Exact/partial biller ID match (fastest - uses primary key)
#     - **Name Search** (search_field='name'): Searches in biller name (uses index)
#     - **Alias Search** (search_field='alias'): Searches in alias name
#     - **Category Search** (search_field='category'): Exact category match (uses composite index)
#     - **Coverage Search** (search_field='coverage'): Searches by coverage area

#     **Performance Optimizations:**
#     - Primary key lookup for exact ID matches (O(1))
#     - Prefix matching with indexes for name searches
#     - Composite index usage for category filtering
#     - Query result limiting for instant response
#     - Optimized OR conditions for universal search

#     **Examples:**
#     - `/search/fast?q=BBPS001` - Universal search for "BBPS001"
#     - `/search/fast?q=BBPS001&search_field=id` - Search by ID only (fastest)
#     - `/search/fast?q=Electricity&search_field=name` - Search by name
#     - `/search/fast?q=Electricity&search_field=category&category=Electricity` - Category filter
#     """
#     logger.info(f"Fast search: q='{q}', field={search_field}, category={category}")

#     # Start with base query
#     base_query = select(Biller)

#     # Build search conditions based on mode
#     search_conditions = []

#     if search_field == "id":
#         # ID search - fastest (primary key)
#         # Try exact match first, then partial
#         search_conditions.append(Biller.blr_id.ilike(f"%{q}%"))

#     elif search_field == "name":
#         # Name search - uses ix_biller_name_search index
#         # Prefix match is fastest with index
#         search_conditions.append(Biller.blr_name.ilike(f"%{q}%"))

#     elif search_field == "alias":
#         # Alias name search
#         search_conditions.append(Biller.blr_alias_name.ilike(f"%{q}%"))

#     elif search_field == "category":
#         # Category search - exact match uses ix_biller_category_name index
#         search_conditions.append(Biller.blr_category_name.ilike(f"%{q}%"))

#     elif search_field == "coverage":
#         # Coverage search
#         search_conditions.append(Biller.blr_coverage.ilike(f"%{q}%"))

#     else:
#         # Universal search - search across all fields
#         # Ordered by likelihood and index usage
#         search_conditions.extend([
#             Biller.blr_id.ilike(f"%{q}%"),           # Primary key
#             Biller.blr_name.ilike(f"%{q}%"),         # Indexed
#             Biller.blr_alias_name.ilike(f"%{q}%"),   # Common search
#             Biller.blr_category_name.ilike(f"%{q}%"), # Indexed
#             Biller.blr_coverage.ilike(f"%{q}%"),     # Less common
#         ])

#     # Apply search conditions
#     if search_conditions:
#         base_query = base_query.where(or_(*search_conditions))

#     # Apply category filter (uses composite index)
#     if category:
#         base_query = base_query.where(Biller.blr_category_name == category)

#     # Optimize ordering based on search field
#     if search_field == "id":
#         base_query = base_query.order_by(Biller.blr_id)
#     elif search_field == "category":
#         # Uses ix_biller_category_name composite index
#         base_query = base_query.order_by(Biller.blr_category_name, Biller.blr_name)
#     else:
#         # Default: order by name (uses index)
#         base_query = base_query.order_by(Biller.blr_name)

#     # Apply pagination
#     base_query = base_query.offset(skip).limit(limit)

#     # Execute query
#     result = await db.execute(base_query)
#     billers = result.scalars().all()

#     return {
#         "count": len(billers),
#         "search_field": search_field or "universal",
#         "results": [
#             {
#                 "blr_id": b.blr_id,
#                 "blr_name": b.blr_name,
#                 "blr_alias_name": b.blr_alias_name,
#                 "blr_category_name": b.blr_category_name,
#                 "blr_coverage": b.blr_coverage,
#             }
#             for b in billers
#         ],
#     }


# @router.get("/search/exact/{biller_id}")
# @cached(key_prefix="biller_exact", expire=600)
# async def search_biller_exact(
#     biller_id: str,
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Ultra-fast exact biller ID lookup.

#     **Performance: O(1) - Fastest possible query**
#     - Uses primary key index
#     - Direct hash lookup in database
#     - Cached for 10 minutes

#     **Use Case:**
#     When you know the exact biller ID and need instant retrieval.

#     **Example:**
#     - `/search/exact/BBPS001`
#     """
#     logger.info(f"Exact ID lookup: {biller_id}")

#     # Direct primary key lookup - O(1) complexity
#     query = select(Biller).where(Biller.blr_id == biller_id)
#     result = await db.execute(query)
#     biller = result.scalar_one_or_none()

#     if not biller:
#         raise HTTPException(status_code=404, detail=f"Biller {biller_id} not found")

#     return {
#         "blr_id": biller.blr_id,
#         "blr_name": biller.blr_name,
#         "blr_alias_name": biller.blr_alias_name,
#         "blr_category_name": biller.blr_category_name,
#         "blr_coverage": biller.blr_coverage,
#     }


# @router.get("/search/autocomplete")
# @cached(key_prefix="biller_autocomplete", expire=300)
# async def autocomplete_billers(
#     q: str = Query(..., min_length=2, description="Search query for autocomplete"),
#     field: str = Query("name", description="Field to search: 'name' or 'id'"),
#     limit: int = Query(10, ge=1, le=50),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Lightning-fast autocomplete for biller search.

#     **Performance:**
#     - Prefix matching with database indexes
#     - Limited results (max 10-50) for instant response
#     - Cached for 5 minutes
#     - Returns minimal data for speed

#     **Use Case:**
#     Real-time search suggestions as users type.

#     **Examples:**
#     - `/search/autocomplete?q=Elect&field=name` - Name suggestions
#     - `/search/autocomplete?q=BBPS&field=id` - ID suggestions
#     """
#     logger.info(f"Autocomplete: q='{q}', field={field}")

#     # Build optimized prefix query
#     if field == "id":
#         # ID prefix search (uses primary key index)
#         query = (
#             select(Biller.blr_id, Biller.blr_name, Biller.blr_category_name)
#             .where(Biller.blr_id.ilike(f"{q}%"))
#             .order_by(Biller.blr_id)
#             .limit(limit)
#         )
#     else:
#         # Name prefix search (uses ix_biller_name_search index)
#         query = (
#             select(Biller.blr_id, Biller.blr_name, Biller.blr_category_name)
#             .where(Biller.blr_name.ilike(f"{q}%"))
#             .order_by(Biller.blr_name)
#             .limit(limit)
#         )

#     result = await db.execute(query)
#     suggestions = result.all()

#     return {
#         "count": len(suggestions),
#         "suggestions": [
#             {
#                 "blr_id": s[0],
#                 "blr_name": s[1],
#                 "blr_category_name": s[2],
#             }
#             for s in suggestions
#         ],
#     }


# @router.post("/search/bulk")
# async def bulk_search_billers(
#     biller_ids: List[str] = Body(..., description="List of biller IDs to fetch"),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Bulk fetch multiple billers by ID in a single query.

#     **Performance:**
#     - Single database query using IN clause
#     - Primary key lookups (very fast)
#     - More efficient than multiple individual requests

#     **Use Case:**
#     When you need to fetch details for multiple billers at once.

#     **Example Request Body:**
#     ```json
#     {
#         "biller_ids": ["BBPS001", "BBPS002", "BBPS003"]
#     }
#     ```

#     **Limits:**
#     - Maximum 100 biller IDs per request
#     """
#     if len(biller_ids) > 100:
#         raise HTTPException(
#             status_code=400,
#             detail="Maximum 100 biller IDs allowed per bulk search"
#         )

#     logger.info(f"Bulk search for {len(biller_ids)} billers")

#     # Optimized IN query using primary key index
#     query = (
#         select(Biller)
#         .where(Biller.blr_id.in_(biller_ids))
#         .order_by(Biller.blr_name)
#     )

#     result = await db.execute(query)
#     billers = result.scalars().all()

#     return {
#         "requested": len(biller_ids),
#         "found": len(billers),
#         "results": [
#             {
#                 "blr_id": b.blr_id,
#                 "blr_name": b.blr_name,
#                 "blr_alias_name": b.blr_alias_name,
#                 "blr_category_name": b.blr_category_name,
#                 "blr_coverage": b.blr_coverage,
#             }
#             for b in billers
#         ],
#     }


# @router.get("/search")
# async def search_billers(
#     q: str = Query(..., min_length=2, description="Search query"),
#     category: Optional[str] = None,
#     skip: int = Query(0, ge=0),
#     limit: int = Query(50, ge=1, le=500),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Search billers by name (optimized with ILIKE and index).

#     Performance:
#     - Uses index on blr_name for prefix searches
#     - PostgreSQL ILIKE for case-insensitive search
#     """
#     logger.info(f"Searching billers with query: {q}")

#     # Build optimized search query
#     query = select(Biller)

#     # Search in name (uses index for prefix match)
#     query = query.where(
#         or_(
#             Biller.blr_name.ilike(f"{q}%"),  # Prefix match (can use index)
#             Biller.blr_id.ilike(f"%{q}%"),
#         )
#     )

#     # Optional category filter
#     if category:
#         query = query.where(Biller.blr_category_name == category)

#     # Order and paginate
#     query = query.order_by(Biller.blr_name).offset(skip).limit(limit)

#     result = await db.execute(query)
#     billers = result.scalars().all()

#     return {
#         "count": len(billers),
#         "results": [
#             {
#                 "blr_id": b.blr_id,
#                 "blr_name": b.blr_name,
#                 "blr_category_name": b.blr_category_name,
#                 "blr_coverage": b.blr_coverage,
#             }
#             for b in billers
#         ],
#     }


# @router.get("/mdm/{biller_id}")
# @cached(key_prefix="biller_mdm", expire=3600)  # Cache for 1 hour
# async def get_biller_mdm(
#     biller_id: str,
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get biller MDM by ID (optimized with index lookup).

#     Performance: Uses composite index on (blr_id, category).
#     """
#     logger.info(f"Fetching MDM for biller: {biller_id}")

#     # Uses ix_mdm_biller_id index
#     query = select(BillerMDM).where(BillerMDM.blr_id == biller_id)

#     result = await db.execute(query)
#     mdm = result.scalar_one_or_none()

#     if not mdm:
#         raise HTTPException(status_code=404, detail=f"MDM for biller {biller_id} not found")

#     return {
#         "blr_id": mdm.blr_id,
#         "category": mdm.category,
#         "mdm_xml": mdm.mdm_xml,
#         "image_base64": mdm.image_base64,
#         "created_at": mdm.created_at.isoformat() if mdm.created_at else None,
#         "updated_at": mdm.updated_at.isoformat() if mdm.updated_at else None,
#     }


# @router.get("/stats")
# @cached(key_prefix="biller_stats", expire=300)
# async def get_biller_stats(db: AsyncSession = Depends(get_db)):
#     """
#     Get biller statistics (optimized aggregation queries).

#     Performance: Uses COUNT aggregations with indexes.
#     """
#     logger.info("Fetching biller statistics")

#     # Total billers
#     total_query = select(func.count(Biller.blr_id))
#     total_result = await db.execute(total_query)
#     total = total_result.scalar()

#     # Billers by category
#     category_query = select(
#         Biller.blr_category_name, func.count(Biller.blr_id).label("count")
#     ).group_by(Biller.blr_category_name).order_by(func.count(Biller.blr_id).desc())

#     category_result = await db.execute(category_query)
#     categories = category_result.all()

#     return {
#         "total_billers": total,
#         "by_category": [{"category": cat, "count": count} for cat, count in categories],
#     }





# @router.get("/ui-info/{biller_id}", response_model=BillerInfoForUIResponse)
# @cached(key_prefix="biller_ui_info", expire=3600)  # Cache for 1 hour
# async def get_biller_info_for_ui(
#     biller_id: str,
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get comprehensive biller information formatted for fintech app UI.

#     **Returns:**
#     - billerId: Unique biller ID
#     - billerName: Display name
#     - doesSupportUserInput: Whether biller accepts ad-hoc (custom) amounts (from billerAdhoc)
#     - doesSupportBillFetch: Whether bill fetch is supported (from billerFetchRequirement)
#     - isBillFetchMandatory: Whether bill fetch is mandatory
#     - doesSupportBillValidation: Whether validation API is supported
#     - inputParams: List of required input parameters with validation rules
#     - paymentChannels: Supported payment channels (INT, MOB, AGT, etc.) with limits
#     - paymentModes: Supported payment modes (UPI, Cards, NetBanking, etc.) with limits
#     - Other configuration details (timeout, coverage, category, etc.)

#     **Performance:**
#     - Uses indexed query on biller_id (O(1) lookup)
#     - Eager loads related data (input params, payment channels, modes)
#     - Cached for 1 hour for instant responses
#     - Returns 404 if biller not found

#     **Use Cases:**
#     - Display biller details on payment page
#     - Validate user input before API calls
#     - Show supported payment options to users
#     - Determine whether to show bill fetch or direct payment UI
#     """
#     logger.info(f"Fetching UI info for biller: {biller_id}")

#     # Query biller configuration with XML fields
#     config_query = (
#         select(BillerConfiguration)
#         .where(BillerConfiguration.biller_id == biller_id)
#     )

#     result = await db.execute(config_query)
#     config = result.scalar_one_or_none()

#     if not config:
#         raise HTTPException(
#             status_code=404,
#             detail=f"Biller configuration not found for ID: {biller_id}"
#         )

#     # Query biller image from Biller table
#     biller_query = select(Biller).where(Biller.blr_id == biller_id)
#     biller_result = await db.execute(biller_query)
#     biller = biller_result.scalar_one_or_none()

#     # Parse XML fields to JSON
#     input_params_list = parse_input_params_xml(config.biller_input_params_xml or "")
#     payment_channels_list = parse_payment_channels_xml(config.biller_payment_channels_xml or "")
#     payment_modes_list = parse_payment_modes_xml(config.biller_payment_modes_xml or "")

#     # Transform data for UI-friendly response
#     fetch_requirement = config.biller_fetch_requirement or "NOT_SUPPORTED"
#     validation_requirement = config.biller_support_bill_validation or "NOT_SUPPORTED"
#     plan_requirement = config.plan_mdm_requirement or "NOT_SUPPORTED"

#     response_data = {
#         # Basic info
#         "billerId": config.biller_id,
#         "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
#         "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
#         "billerCoverage": config.biller_coverage,
#         "billerDescription": config.biller_description,
#         "billerImage": biller.blr_image if biller else None,

#         # Feature flags (user-friendly booleans)
#         "doesSupportUserInput": config.biller_adhoc if config.biller_adhoc is not None else False,
#         "doesSupportBillFetch": fetch_requirement != "NOT_SUPPORTED",
#         "isBillFetchMandatory": fetch_requirement == "MANDATORY",
#         "doesSupportBillValidation": validation_requirement != "NOT_SUPPORTED",
#         "isBillValidationMandatory": validation_requirement == "MANDATORY",

#         # Payment configuration
#         "paymentExactness": config.biller_payment_exactness,
#         "supportsPendingStatus": config.support_pending_status,
#         "supportsDeemedPayment": config.support_deemed,
#         "billerTimeout": config.biller_timeout,

#         # Plan support
#         "supportsPlanFetch": plan_requirement != "NOT_SUPPORTED",
#         "isPlanFetchMandatory": plan_requirement == "MANDATORY",

#         # Parsed XML data as JSON (converted from XML strings)
#         "inputParams": input_params_list,
#         "paymentChannels": payment_channels_list,
#         "paymentModes": payment_modes_list,

#         # Additional configuration
#         "amountOptions": config.biller_amount_options,
#         "additionalInfo": config.biller_additional_info,

#         # Metadata
#         "createdAt": config.created_at,
#         "updatedAt": config.updated_at
#     }

#     return response_data


# @router.get("/search-by-tag/{tag_name}")
# async def search_billers_by_xml_tag(
#     tag_name: str,
#     skip: int = Query(0, ge=0),
#     limit: int = Query(100, ge=1, le=500),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Search through all billers' configuration for a specific XML tag and return billers where the tag value is not null/empty.

#     **Common Tag Names:**
#     - `rechargeAmountInValidationRequest` - Whether amount is required in validation request
#     - `billerFetchRequiremet` - Bill fetch requirement (MANDATORY, OPTIONAL, NOT_SUPPORTED)
#     - `billerSupportBillValidation` - Bill validation support
#     - `planMdmRequirement` - Plan MDM requirement

#     **Example:**
#     - `/search-by-tag/rechargeAmountInValidationRequest` - Find all billers that require amount in validation

#     **Returns:**
#     List of billers with:
#     - billerId
#     - billerName
#     - billerCategory
#     - tagValue (the actual value of the searched tag)
#     - billerImage

#     **Use Case:**
#     - Find billers with specific configuration requirements
#     - Filter billers by MDM properties
#     - Identify billers that support specific features
#     """
#     logger.info(f"Searching billers by tag: {tag_name}")

#     # Query all biller configurations
#     config_query = select(BillerConfiguration)
#     result = await db.execute(config_query)
#     all_configs = result.scalars().all()

#     # Search through configurations for the tag
#     matched_billers = []

#     # Map common tag names to database fields
#     field_mapping = {
#         "rechargeAmountInValidationRequest": "recharge_amount_in_validation_request",
#         "billerFetchRequiremet": "biller_fetch_requirement",
#         "billerSupportBillValidation": "biller_support_bill_validation",
#         "planMdmRequirement": "plan_mdm_requirement",
#         "billerAdhoc": "biller_adhoc",
#         "billerCoverage": "biller_coverage",
#         "billerPaymentExactness": "biller_payment_exactness",
#         "supportPendingStatus": "support_pending_status",
#         "supportDeemed": "support_deemed",
#         "billerTimeout": "biller_timeout",
#         "billerAmountOptions": "biller_amount_options"
#     }

#     for config in all_configs:
#         tag_value = None

#         # Check if it's a known field in the database
#         if tag_name in field_mapping:
#             field_name = field_mapping[tag_name]
#             tag_value = getattr(config, field_name, None)
#         else:
#             # Search in additional_info JSONB field
#             if config.biller_additional_info and isinstance(config.biller_additional_info, dict):
#                 tag_value = config.biller_additional_info.get(tag_name)

#         # Skip if value is None, empty string, or "NOT_SUPPORTED"
#         if tag_value is None or tag_value == "" or tag_value == "NOT_SUPPORTED":
#             continue

#         # Get biller info for image
#         biller_query = select(Biller).where(Biller.blr_id == config.biller_id)
#         biller_result = await db.execute(biller_query)
#         biller = biller_result.scalar_one_or_none()

#         matched_billers.append({
#             "billerId": config.biller_id,
#             "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
#             "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
#             "billerCoverage": config.biller_coverage,
#             "tagName": tag_name,
#             "tagValue": str(tag_value) if not isinstance(tag_value, (str, int, float, bool)) else tag_value,
#             "billerImage": biller.blr_image if biller else None
#         })

#     # Apply pagination
#     total_matched = len(matched_billers)
#     paginated_results = matched_billers[skip : skip + limit]

#     return {
#         "success": True,
#         "tagSearched": tag_name,
#         "totalMatched": total_matched,
#         "returned": len(paginated_results),
#         "skip": skip,
#         "limit": limit,
#         "billers": paginated_results
#     }


# @router.get("/with-validation-amount")
# async def get_billers_requiring_validation_amount(
#     skip: int = Query(0, ge=0),
#     limit: int = Query(100, ge=1, le=500),
#     db: AsyncSession = Depends(get_db),
# ):
#     """
#     Get all billers that require amount in validation request.

#     This is a convenience endpoint specifically for `rechargeAmountInValidationRequest` tag.

#     **Returns:**
#     List of billers where:
#     - Bill validation is supported
#     - Amount is required in validation request
#     - Complete biller information with input parameters

#     **Use Case:**
#     - Build validation request UI that requires amount input
#     - Filter billers for specific validation workflows
#     - Identify prepaid/recharge billers that need amount validation
#     """
#     logger.info("Fetching billers that require amount in validation request")

#     # Query billers where recharge_amount_in_validation_request is not null/empty
#     query = (
#         select(BillerConfiguration)
#         .where(BillerConfiguration.recharge_amount_in_validation_request.isnot(None))
#         .where(BillerConfiguration.recharge_amount_in_validation_request != "")
#         .where(BillerConfiguration.recharge_amount_in_validation_request != "NOT_SUPPORTED")
#     )

#     result = await db.execute(query)
#     configs = result.scalars().all()

#     # Build response with detailed info
#     billers_list = []
#     for config in configs:
#         # Get biller info
#         biller_query = select(Biller).where(Biller.blr_id == config.biller_id)
#         biller_result = await db.execute(biller_query)
#         biller = biller_result.scalar_one_or_none()

#         # Parse input params
#         input_params_list = parse_input_params_xml(config.biller_input_params_xml or "")

#         billers_list.append({
#             "billerId": config.biller_id,
#             "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
#             "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
#             "billerCoverage": config.biller_coverage,
#             "billerImage": biller.blr_image if biller else None,
#             "rechargeAmountInValidationRequest": config.recharge_amount_in_validation_request,
#             "billerSupportBillValidation": config.biller_support_bill_validation,
#             "inputParams": input_params_list,
#             "billerTimeout": config.biller_timeout
#         })

#     # Apply pagination
#     total = len(billers_list)
#     paginated = billers_list[skip : skip + limit]

#     return {
#         "success": True,
#         "description": "Billers that require amount in validation request",
#         "total": total,
#         "returned": len(paginated),
#         "skip": skip,
#         "limit": limit,
#         "billers": paginated
#     }


"""
Optimized biller endpoints with async PostgreSQL and fast queries.
Uses proper indexing, eager loading, and query optimization.

PERFORMANCE OPTIMIZATION TECHNIQUES:
=====================================

1. DATABASE INDEXING:
   - Primary key index on blr_id (O(1) lookups)
   - Index on blr_name (ix_biller_name_search)
   - Composite index on (blr_category_name, blr_name)
   - All searches leverage these indexes for instant results

2. QUERY OPTIMIZATION:
   - Prefix matching (ILIKE 'term%') uses indexes
   - Direct primary key lookups for exact ID matches
   - Composite index usage for category + name queries
   - Limited result sets (LIMIT) for faster response times

3. CACHING STRATEGY:
   - Redis/in-memory caching for frequent queries
   - Autocomplete cached for 5 minutes
   - Category lists cached for 10 minutes
   - Exact ID lookups cached for 10 minutes
   - Full biller lists cached for 5 minutes

4. ASYNC OPERATIONS:
   - AsyncSession for non-blocking database queries
   - Multiple concurrent requests handled efficiently
   - Better resource utilization

5. SEARCH MODES FOR DIFFERENT USE CASES:
   - Exact ID lookup: O(1) - Fastest (primary key)
   - Autocomplete: Prefix match with small LIMIT - Sub-100ms
   - Fast search: Field-specific or universal - Sub-200ms
   - Bulk search: Multiple IDs in single query - Optimized batch

ADDITIONAL OPTIMIZATION RECOMMENDATIONS:
========================================

For PostgreSQL Full-Text Search (even faster for name searches):
```sql
-- Add GIN index for full-text search
CREATE INDEX idx_biller_name_gin ON billers USING gin(to_tsvector('english', blr_name));

-- Add trigram index for fuzzy matching
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_biller_name_trgm ON billers USING gin(blr_name gin_trgm_ops);
```

For monitoring query performance:
```sql
-- Enable query logging
SET log_min_duration_statement = 100;  -- Log queries > 100ms

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM billers WHERE blr_name ILIKE 'Elect%';
```
"""

import logging
import xml.etree.ElementTree as ET
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.cache import cached
from app.models.optimized_models import (
    Biller,
    BillerMDM,
    BillerConfiguration,
    BillerInputParam,
    BillerPaymentChannel,
    BillerPaymentMode
)
from app.schemas import schemas
from app.schemas.biller_schemas import BillerInfoForUIResponse, BillerInputParamSchema, BillerPaymentChannelSchema, BillerPaymentModeSchema
from app.exceptions import BillerNotFoundException
from app.core.auth import get_current_client
logger = logging.getLogger(__name__)

# router = APIRouter(prefix="/billers", tags=["Billers - Optimized"])
router=APIRouter(prefix="/billers",
    tags=["Billers - Optimized"],
    dependencies=[Depends(get_current_client)])  # <---- PROTECT ALL ROUTES


# ============================================
# XML Parsing Helper Functions
# ============================================

def parse_input_params_xml(xml_string: str) -> List[dict]:
    """Parse biller input parameters from XML to list of dicts."""
    if not xml_string or not xml_string.strip():
        return []

    try:
        root = ET.fromstring(xml_string.strip())
        params = []

        for param_info in root.findall('.//paramInfo'):
            param = {
                "paramName": param_info.findtext('paramName', ''),
                "dataType": param_info.findtext('dataType', ''),
                "isOptional": param_info.findtext('isOptional', 'false').lower() == 'true',
                "minLength": int(param_info.findtext('minLength', '0')) if param_info.findtext('minLength') else None,
                "maxLength": int(param_info.findtext('maxLength', '0')) if param_info.findtext('maxLength') else None,
                "regEx": param_info.findtext('regEx', ''),
                "visibility": param_info.findtext('visibility', 'true').lower() == 'true'
            }
            params.append(param)

        return params
    except Exception as e:
        logger.error(f"Error parsing input params XML: {e}")
        return []



def parse_payment_channels_xml(xml_string: str) -> List[dict]:
    """Parse biller payment channels from XML to list of dicts."""
    if not xml_string or not xml_string.strip():
        return []

    try:
        root = ET.fromstring(xml_string.strip())
        channels = []

        for channel_info in root.findall('.//paymentChannelInfo'):
            channel = {
                "paymentChannelName": channel_info.findtext('paymentChannelName', ''),
                "minAmount": float(channel_info.findtext('minAmount', '0')) / 100 if channel_info.findtext('minAmount') else None,
                "maxAmount": float(channel_info.findtext('maxAmount', '0')) / 100 if channel_info.findtext('maxAmount') else None
            }
            channels.append(channel)

        return channels
    except Exception as e:
        logger.error(f"Error parsing payment channels XML: {e}")
        return []


def parse_payment_modes_xml(xml_string: str) -> List[dict]:
    """Parse biller payment modes from XML to list of dicts."""
    if not xml_string or not xml_string.strip():
        return []

    try:
        root = ET.fromstring(xml_string.strip())
        modes = []

        for mode_info in root.findall('.//paymentModeInfo'):
            mode = {
                "paymentMode": mode_info.findtext('paymentMode', ''),
                "minAmount": float(mode_info.findtext('minAmount', '0')) / 100 if mode_info.findtext('minAmount') else None,
                "maxAmount": float(mode_info.findtext('maxAmount', '0')) / 100 if mode_info.findtext('maxAmount') else None
            }
            modes.append(mode)

        return modes
    except Exception as e:
        logger.error(f"Error parsing payment modes XML: {e}")
        return []


@router.get("/", response_model=List[dict])
@cached(key_prefix="all_billers", expire=300)  # Cache for 5 minutes
async def get_all_billers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all billers with pagination (optimized async query).

    Performance optimizations:
    - Uses limit/offset for pagination
    - Cached for 5 minutes
    - Index on blr_name for sorting
    """
    logger.info(f"Fetching billers (skip={skip}, limit={limit})")

    # Optimized query with ordering
    query = (
        select(Biller)
        .order_by(Biller.blr_category_name, Biller.blr_name)
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    billers = result.scalars().all()

    return [
        {
            "blr_id": b.blr_id,
            "blr_name": b.blr_name,
            "blr_category_name": b.blr_category_name,
            "blr_coverage": b.blr_coverage,
            "blr_image": b.blr_image,
        }
        for b in billers
    ]


@router.get("/count")
@cached(key_prefix="billers_count", expire=600)  # Cache for 10 minutes
async def get_billers_count(
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get total count of billers (fast count query)."""
    query = select(func.count(Biller.blr_id))

    if category:
        query = query.where(Biller.blr_category_name == category)

    result = await db.execute(query)
    count = result.scalar()

    return {"count": count}


@router.post("/info")
async def get_biller_info(
    biller: schemas.GetBillerInfoInput,
    db: AsyncSession = Depends(get_db),
):
    """
    Get specific biller by ID (optimized with primary key lookup).

    Performance: O(1) lookup using primary key index.
    """
    logger.info(f"Fetching biller info for ID: {biller.billerid}")

    # Direct primary key lookup (fastest)
    query = select(Biller).where(Biller.blr_id == biller.billerid)
    result = await db.execute(query)
    biller_obj = result.scalar_one_or_none()

    if not biller_obj:
        raise HTTPException(status_code=404, detail=f"Biller {biller.billerid} not found")

    return {
        "blr_id": biller_obj.blr_id,
        "blr_name": biller_obj.blr_name,
        "blr_category_name": biller_obj.blr_category_name,
        "blr_coverage": biller_obj.blr_coverage,
        "blr_image": biller_obj.blr_image,
    }


@router.get("/by-category/")
@cached(key_prefix="billers_by_category", expire=300)
async def get_billers_by_category(
    category: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    """
    Get billers by category (optimized with index scan).

    Performance: Uses composite index on (category, name).
    """
    logger.info(f"Fetching billers for category: {category}")

    # Uses ix_biller_category_name composite index
    query = (
        select(Biller)
        .where(Biller.blr_category_name == category)
        .order_by(Biller.blr_name)
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    billers = result.scalars().all()

    return [
        {
            "blr_id": b.blr_id,
            "blr_name": b.blr_name,
            "blr_category_name": b.blr_category_name,
            "blr_coverage": b.blr_coverage,
            "blr_image": b.blr_image,
        }
        for b in billers
    ]


@router.get("/categories/")
@cached(key_prefix="biller_categories", expire=600)  # Cache for 10 minutes
async def get_biller_categories(db: AsyncSession = Depends(get_db)):
    """
    Get all distinct categories (optimized distinct query).

    Performance: Uses index on blr_category_name.
    """
    logger.info("Fetching all biller categories")

    # Optimized distinct query
    query = select(Biller.blr_category_name).distinct().order_by(Biller.blr_category_name)

    result = await db.execute(query)
    categories = result.scalars().all()

    return list(categories)


@router.get("/search/fast")
async def fast_search_billers(
    q: str = Query(..., min_length=1, description="Search query"),
    search_field: Optional[str] = Query(None, description="Specific field to search: 'id', 'name', 'alias', 'category', 'coverage', or leave empty for universal"),
    category: Optional[str] = Query(None, description="Filter by category"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Ultra-fast biller search with multiple modes.

    **Search Modes:**
    - **Universal Search** (no search_field): Searches across ID, name, alias, category
    - **ID Search** (search_field='id'): Exact/partial biller ID match (fastest - uses primary key)
    - **Name Search** (search_field='name'): Searches in biller name (uses index)
    - **Alias Search** (search_field='alias'): Searches in alias name
    - **Category Search** (search_field='category'): Exact category match (uses composite index)
    - **Coverage Search** (search_field='coverage'): Searches by coverage area

    **Performance Optimizations:**
    - Primary key lookup for exact ID matches (O(1))
    - Prefix matching with indexes for name searches
    - Composite index usage for category filtering
    - Query result limiting for instant response
    - Optimized OR conditions for universal search

    **Examples:**
    - `/search/fast?q=BBPS001` - Universal search for "BBPS001"
    - `/search/fast?q=BBPS001&search_field=id` - Search by ID only (fastest)
    - `/search/fast?q=Electricity&search_field=name` - Search by name
    - `/search/fast?q=Electricity&search_field=category&category=Electricity` - Category filter
    """
    logger.info(f"Fast search: q='{q}', field={search_field}, category={category}")

    # Start with base query
    base_query = select(Biller)

    # Build search conditions based on mode
    search_conditions = []

    if search_field == "id":
        # ID search - fastest (primary key)
        # Try exact match first, then partial
        search_conditions.append(Biller.blr_id.ilike(f"%{q}%"))

    elif search_field == "name":
        # Name search - uses ix_biller_name_search index
        # Prefix match is fastest with index
        search_conditions.append(Biller.blr_name.ilike(f"%{q}%"))

    elif search_field == "alias":
        # Alias name search
        search_conditions.append(Biller.blr_alias_name.ilike(f"%{q}%"))

    elif search_field == "category":
        # Category search - exact match uses ix_biller_category_name index
        search_conditions.append(Biller.blr_category_name.ilike(f"%{q}%"))

    elif search_field == "coverage":
        # Coverage search
        search_conditions.append(Biller.blr_coverage.ilike(f"%{q}%"))

    else:
        # Universal search - search across all fields
        # Ordered by likelihood and index usage
        search_conditions.extend([
            Biller.blr_id.ilike(f"%{q}%"),           # Primary key
            Biller.blr_name.ilike(f"%{q}%"),         # Indexed
            Biller.blr_alias_name.ilike(f"%{q}%"),   # Common search
            Biller.blr_category_name.ilike(f"%{q}%"), # Indexed
            Biller.blr_coverage.ilike(f"%{q}%"),     # Less common
        ])

    # Apply search conditions
    if search_conditions:
        base_query = base_query.where(or_(*search_conditions))

    # Apply category filter (uses composite index)
    if category:
        base_query = base_query.where(Biller.blr_category_name == category)

    # Optimize ordering based on search field
    if search_field == "id":
        base_query = base_query.order_by(Biller.blr_id)
    elif search_field == "category":
        # Uses ix_biller_category_name composite index
        base_query = base_query.order_by(Biller.blr_category_name, Biller.blr_name)
    else:
        # Default: order by name (uses index)
        base_query = base_query.order_by(Biller.blr_name)

    # Apply pagination
    base_query = base_query.offset(skip).limit(limit)

    # Execute query
    result = await db.execute(base_query)
    billers = result.scalars().all()

    return {
        "count": len(billers),
        "search_field": search_field or "universal",
        "results": [
            {
                "blr_id": b.blr_id,
                "blr_name": b.blr_name,
                "blr_alias_name": b.blr_alias_name,
                "blr_category_name": b.blr_category_name,
                "blr_coverage": b.blr_coverage,
                "blr_image": b.blr_image,
            }
            for b in billers
        ],
    }


@router.get("/search/exact/{biller_id}")
@cached(key_prefix="biller_exact", expire=600)
async def search_biller_exact(
    biller_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Ultra-fast exact biller ID lookup.

    **Performance: O(1) - Fastest possible query**
    - Uses primary key index
    - Direct hash lookup in database
    - Cached for 10 minutes

    **Use Case:**
    When you know the exact biller ID and need instant retrieval.

    **Example:**
    - `/search/exact/BBPS001`
    """
    logger.info(f"Exact ID lookup: {biller_id}")

    # Direct primary key lookup - O(1) complexity
    query = select(Biller).where(Biller.blr_id == biller_id)
    result = await db.execute(query)
    biller = result.scalar_one_or_none()

    if not biller:
        raise HTTPException(status_code=404, detail=f"Biller {biller_id} not found")

    return {
        "blr_id": biller.blr_id,
        "blr_name": biller.blr_name,
        "blr_alias_name": biller.blr_alias_name,
        "blr_category_name": biller.blr_category_name,
        "blr_coverage": biller.blr_coverage,
        "blr_image": biller.blr_image,
    }


@router.get("/search/autocomplete")
@cached(key_prefix="biller_autocomplete", expire=300)
async def autocomplete_billers(
    q: str = Query(..., min_length=2, description="Search query for autocomplete"),
    field: str = Query("name", description="Field to search: 'name' or 'id'"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """
    Lightning-fast autocomplete for biller search.

    **Performance:**
    - Prefix matching with database indexes
    - Limited results (max 10-50) for instant response
    - Cached for 5 minutes
    - Returns minimal data for speed

    **Use Case:**
    Real-time search suggestions as users type.

    **Examples:**
    - `/search/autocomplete?q=Elect&field=name` - Name suggestions
    - `/search/autocomplete?q=BBPS&field=id` - ID suggestions
    """
    logger.info(f"Autocomplete: q='{q}', field={field}")

    # Build optimized prefix query
    if field == "id":
        # ID prefix search (uses primary key index)
        query = (
            select(Biller.blr_id, Biller.blr_name, Biller.blr_category_name, Biller.blr_image)
            .where(Biller.blr_id.ilike(f"{q}%"))
            .order_by(Biller.blr_id)
            .limit(limit)
        )
    else:
        # Name prefix search (uses ix_biller_name_search index)
        query = (
            select(Biller.blr_id, Biller.blr_name, Biller.blr_category_name, Biller.blr_image)
            .where(Biller.blr_name.ilike(f"{q}%"))
            .order_by(Biller.blr_name)
            .limit(limit)
        )

    result = await db.execute(query)
    suggestions = result.all()

    return {
        "count": len(suggestions),
        "suggestions": [
            {
                "blr_id": s[0],
                "blr_name": s[1],
                "blr_category_name": s[2],
                "blr_image": s[3],
            }
            for s in suggestions
        ],
    }


@router.post("/search/bulk")
async def bulk_search_billers(
    biller_ids: List[str] = Body(..., description="List of biller IDs to fetch"),
    db: AsyncSession = Depends(get_db),
):
    """
    Bulk fetch multiple billers by ID in a single query.

    **Performance:**
    - Single database query using IN clause
    - Primary key lookups (very fast)
    - More efficient than multiple individual requests

    **Use Case:**
    When you need to fetch details for multiple billers at once.

    **Example Request Body:**
    ```json
    {
        "biller_ids": ["BBPS001", "BBPS002", "BBPS003"]
    }
    ```

    **Limits:**
    - Maximum 100 biller IDs per request
    """
    if len(biller_ids) > 100:
        raise HTTPException(
            status_code=400,
            detail="Maximum 100 biller IDs allowed per bulk search"
        )

    logger.info(f"Bulk search for {len(biller_ids)} billers")

    # Optimized IN query using primary key index
    query = (
        select(Biller)
        .where(Biller.blr_id.in_(biller_ids))
        .order_by(Biller.blr_name)
    )

    result = await db.execute(query)
    billers = result.scalars().all()

    return {
        "requested": len(biller_ids),
        "found": len(billers),
        "results": [
            {
                "blr_id": b.blr_id,
                "blr_name": b.blr_name,
                "blr_alias_name": b.blr_alias_name,
                "blr_category_name": b.blr_category_name,
                "blr_coverage": b.blr_coverage,
                "blr_image": b.blr_image,
            }
            for b in billers
        ],
    }


@router.get("/search")
async def search_billers(
    q: str = Query(..., min_length=2, description="Search query"),
    category: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Search billers by name (optimized with ILIKE and index).

    Performance:
    - Uses index on blr_name for prefix searches
    - PostgreSQL ILIKE for case-insensitive search
    """
    logger.info(f"Searching billers with query: {q}")

    # Build optimized search query
    query = select(Biller)

    # Search in name (uses index for prefix match)
    query = query.where(
        or_(
            Biller.blr_name.ilike(f"{q}%"),  # Prefix match (can use index)
            Biller.blr_id.ilike(f"%{q}%"),
        )
    )

    # Optional category filter
    if category:
        query = query.where(Biller.blr_category_name == category)

    # Order and paginate
    query = query.order_by(Biller.blr_name).offset(skip).limit(limit)

    result = await db.execute(query)
    billers = result.scalars().all()

    return {
        "count": len(billers),
        "results": [
            {
                "blr_id": b.blr_id,
                "blr_name": b.blr_name,
                "blr_category_name": b.blr_category_name,
                "blr_coverage": b.blr_coverage,
                "blr_image": b.blr_image,
            }
            for b in billers
        ],
    }


@router.get("/mdm/{biller_id}")
@cached(key_prefix="biller_mdm", expire=3600)  # Cache for 1 hour
async def get_biller_mdm(
    biller_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get biller MDM by ID (optimized with index lookup).

    Performance: Uses composite index on (blr_id, category).
    """
    logger.info(f"Fetching MDM for biller: {biller_id}")

    # Uses ix_mdm_biller_id index
    query = select(BillerMDM).where(BillerMDM.blr_id == biller_id)

    result = await db.execute(query)
    mdm = result.scalar_one_or_none()

    if not mdm:
        raise HTTPException(status_code=404, detail=f"MDM for biller {biller_id} not found")

    return {
        "blr_id": mdm.blr_id,
        "category": mdm.category,
        "mdm_xml": mdm.mdm_xml,
        "image_base64": mdm.image_base64,
        "created_at": mdm.created_at.isoformat() if mdm.created_at else None,
        "updated_at": mdm.updated_at.isoformat() if mdm.updated_at else None,
    }


@router.get("/stats")
@cached(key_prefix="biller_stats", expire=300)
async def get_biller_stats(db: AsyncSession = Depends(get_db)):
    """
    Get biller statistics (optimized aggregation queries).

    Performance: Uses COUNT aggregations with indexes.
    """
    logger.info("Fetching biller statistics")

    # Total billers
    total_query = select(func.count(Biller.blr_id))
    total_result = await db.execute(total_query)
    total = total_result.scalar()

    # Billers by category
    category_query = select(
        Biller.blr_category_name, func.count(Biller.blr_id).label("count")
    ).group_by(Biller.blr_category_name).order_by(func.count(Biller.blr_id).desc())

    category_result = await db.execute(category_query)
    categories = category_result.all()

    return {
        "total_billers": total,
        "by_category": [{"category": cat, "count": count} for cat, count in categories],
    }


@router.get("/ui-info/{biller_id}", response_model=BillerInfoForUIResponse)
@cached(key_prefix="biller_ui_info", expire=3600)  # Cache for 1 hour
async def get_biller_info_for_ui(
    biller_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get comprehensive biller information formatted for fintech app UI.

    **Returns:**
    - billerId: Unique biller ID
    - billerName: Display name
    - doesSupportUserInput: Whether biller accepts ad-hoc (custom) amounts (from billerAdhoc)
    - doesSupportBillFetch: Whether bill fetch is supported (from billerFetchRequirement)
    - isBillFetchMandatory: Whether bill fetch is mandatory
    - doesSupportBillValidation: Whether validation API is supported
    - inputParams: List of required input parameters with validation rules
    - paymentChannels: Supported payment channels (INT, MOB, AGT, etc.) with limits
    - paymentModes: Supported payment modes (UPI, Cards, NetBanking, etc.) with limits
    - Other configuration details (timeout, coverage, category, etc.)

    **Performance:**
    - Uses indexed query on biller_id (O(1) lookup)
    - Eager loads related data (input params, payment channels, modes)
    - Cached for 1 hour for instant responses
    - Returns 404 if biller not found

    **Use Cases:**
    - Display biller details on payment page
    - Validate user input before API calls
    - Show supported payment options to users
    - Determine whether to show bill fetch or direct payment UI
    """
    logger.info(f"Fetching UI info for biller: {biller_id}")

    # Query biller configuration with XML fields
    config_query = (
        select(BillerConfiguration)
        .where(BillerConfiguration.biller_id == biller_id)
    )

    result = await db.execute(config_query)
    config = result.scalar_one_or_none()

    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Biller configuration not found for ID: {biller_id}"
        )

    # Query biller image from Biller table
    biller_query = select(Biller).where(Biller.blr_id == biller_id)
    biller_result = await db.execute(biller_query)
    biller = biller_result.scalar_one_or_none()

    # Parse XML fields to JSON
    input_params_list = parse_input_params_xml(config.biller_input_params_xml or "")
    payment_channels_list = parse_payment_channels_xml(config.biller_payment_channels_xml or "")
    payment_modes_list = parse_payment_modes_xml(config.biller_payment_modes_xml or "")

    # Transform data for UI-friendly response
    fetch_requirement = config.biller_fetch_requirement or "NOT_SUPPORTED"
    validation_requirement = config.biller_support_bill_validation or "NOT_SUPPORTED"
    plan_requirement = config.plan_mdm_requirement or "NOT_SUPPORTED"

    response_data = {
        # Basic info
        "billerId": config.biller_id,
        "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
        "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
        "billerCoverage": config.biller_coverage,
        "billerDescription": config.biller_description,
        "billerImage": biller.blr_image if biller else None,

        # Feature flags (user-friendly booleans)
        "doesSupportUserInput": config.biller_adhoc if config.biller_adhoc is not None else False,
        "doesSupportBillFetch": fetch_requirement != "NOT_SUPPORTED",
        "isBillFetchMandatory": fetch_requirement == "MANDATORY",
        "doesSupportBillValidation": validation_requirement != "NOT_SUPPORTED",
        "isBillValidationMandatory": validation_requirement == "MANDATORY",

        # Payment configuration
        "paymentExactness": config.biller_payment_exactness,
        "supportsPendingStatus": config.support_pending_status,
        "supportsDeemedPayment": config.support_deemed,
        "billerTimeout": config.biller_timeout,

        # Plan support
        "supportsPlanFetch": plan_requirement != "NOT_SUPPORTED",
        "isPlanFetchMandatory": plan_requirement == "MANDATORY",

        # Parsed XML data as JSON (converted from XML strings)
        "inputParams": input_params_list,
        "paymentChannels": payment_channels_list,
        "paymentModes": payment_modes_list,

        # Additional configuration
        "amountOptions": config.biller_amount_options,
        "additionalInfo": config.biller_additional_info,

        # Metadata
        "createdAt": config.created_at,
        "updatedAt": config.updated_at
    }

    return response_data


@router.get("/search-by-tag/{tag_name}")
async def search_billers_by_xml_tag(
    tag_name: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Search through all billers' configuration for a specific XML tag and return billers where the tag value is not null/empty.

    **Common Tag Names:**
    - `rechargeAmountInValidationRequest` - Whether amount is required in validation request
    - `billerFetchRequiremet` - Bill fetch requirement (MANDATORY, OPTIONAL, NOT_SUPPORTED)
    - `billerSupportBillValidation` - Bill validation support
    - `planMdmRequirement` - Plan MDM requirement

    **Example:**
    - `/search-by-tag/rechargeAmountInValidationRequest` - Find all billers that require amount in validation

    **Returns:**
    List of billers with:
    - billerId
    - billerName
    - billerCategory
    - tagValue (the actual value of the searched tag)
    - billerImage

    **Use Case:**
    - Find billers with specific configuration requirements
    - Filter billers by MDM properties
    - Identify billers that support specific features
    """
    logger.info(f"Searching billers by tag: {tag_name}")

    # Query all biller configurations
    config_query = select(BillerConfiguration)
    result = await db.execute(config_query)
    all_configs = result.scalars().all()

    # Search through configurations for the tag
    matched_billers = []

    # Map common tag names to database fields
    field_mapping = {
        "rechargeAmountInValidationRequest": "recharge_amount_in_validation_request",
        "billerFetchRequiremet": "biller_fetch_requirement",
        "billerSupportBillValidation": "biller_support_bill_validation",
        "planMdmRequirement": "plan_mdm_requirement",
        "billerAdhoc": "biller_adhoc",
        "billerCoverage": "biller_coverage",
        "billerPaymentExactness": "biller_payment_exactness",
        "supportPendingStatus": "support_pending_status",
        "supportDeemed": "support_deemed",
        "billerTimeout": "biller_timeout",
        "billerAmountOptions": "biller_amount_options"
    }

    for config in all_configs:
        tag_value = None

        # Check if it's a known field in the database
        if tag_name in field_mapping:
            field_name = field_mapping[tag_name]
            tag_value = getattr(config, field_name, None)
        else:
            # Search in additional_info JSONB field
            if config.biller_additional_info and isinstance(config.biller_additional_info, dict):
                tag_value = config.biller_additional_info.get(tag_name)

        # Skip if value is None, empty string, or "NOT_SUPPORTED"
        if tag_value is None or tag_value == "" or tag_value == "NOT_SUPPORTED":
            continue

        # Get biller info for image
        biller_query = select(Biller).where(Biller.blr_id == config.biller_id)
        biller_result = await db.execute(biller_query)
        biller = biller_result.scalar_one_or_none()

        matched_billers.append({
            "billerId": config.biller_id,
            "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
            "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
            "billerCoverage": config.biller_coverage,
            "tagName": tag_name,
            "tagValue": str(tag_value) if not isinstance(tag_value, (str, int, float, bool)) else tag_value,
            "billerImage": biller.blr_image if biller else None
        })

    # Apply pagination
    total_matched = len(matched_billers)
    paginated_results = matched_billers[skip : skip + limit]

    return {
        "success": True,
        "tagSearched": tag_name,
        "totalMatched": total_matched,
        "returned": len(paginated_results),
        "skip": skip,
        "limit": limit,
        "billers": paginated_results
    }


@router.get("/with-validation-amount")
async def get_billers_requiring_validation_amount(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all billers that require amount in validation request.

    This is a convenience endpoint specifically for `rechargeAmountInValidationRequest` tag.

    **Returns:**
    List of billers where:
    - Bill validation is supported
    - Amount is required in validation request
    - Complete biller information with input parameters

    **Use Case:**
    - Build validation request UI that requires amount input
    - Filter billers for specific validation workflows
    - Identify prepaid/recharge billers that need amount validation
    """
    logger.info("Fetching billers that require amount in validation request")

    # Query billers where recharge_amount_in_validation_request is not null/empty
    query = (
        select(BillerConfiguration)
        .where(BillerConfiguration.recharge_amount_in_validation_request.isnot(None))
        .where(BillerConfiguration.recharge_amount_in_validation_request != "")
        .where(BillerConfiguration.recharge_amount_in_validation_request != "NOT_SUPPORTED")
    )

    result = await db.execute(query)
    configs = result.scalars().all()

    # Build response with detailed info
    billers_list = []
    for config in configs:
        # Get biller info
        biller_query = select(Biller).where(Biller.blr_id == config.biller_id)
        biller_result = await db.execute(biller_query)
        biller = biller_result.scalar_one_or_none()

        # Parse input params
        input_params_list = parse_input_params_xml(config.biller_input_params_xml or "")

        billers_list.append({
            "billerId": config.biller_id,
            "billerName": config.biller_name or (biller.blr_name if biller else "Unknown"),
            "billerCategory": config.biller_category or (biller.blr_category_name if biller else None),
            "billerCoverage": config.biller_coverage,
            "billerImage": biller.blr_image if biller else None,
            "rechargeAmountInValidationRequest": config.recharge_amount_in_validation_request,
            "billerSupportBillValidation": config.biller_support_bill_validation,
            "inputParams": input_params_list,
            "billerTimeout": config.biller_timeout
        })

    # Apply pagination
    total = len(billers_list)
    paginated = billers_list[skip : skip + limit]

    return {
        "success": True,
        "description": "Billers that require amount in validation request",
        "total": total,
        "returned": len(paginated),
        "skip": skip,
        "limit": limit,
        "billers": paginated
    }
