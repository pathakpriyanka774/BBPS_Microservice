"""Admin-related API endpoints."""

import logging
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.models import models
from app.core.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/upload-billers/")
async def upload_billers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload biller data from an Excel file into the database.

    Expects an Excel file with columns: blr_id, blr_name, blr_category_name, blr_coverage
    """
    logger.info(f"Uploading billers from file: {file.filename}")

    try:
        # Read Excel file
        contents = await file.read()

        # Save temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # Read with pandas
        df = pd.read_excel(tmp_path)

        # Validate required columns
        required_columns = ["blr_id", "blr_name", "blr_category_name", "blr_coverage"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {', '.join(missing_columns)}"
            )

        # Insert data
        count = 0
        for _, row in df.iterrows():
            biller = models.Biller(
                blr_id=row["blr_id"],
                blr_name=row["blr_name"],
                blr_category_name=row["blr_category_name"],
                blr_coverage=row["blr_coverage"],
            )
            db.merge(biller)  # Merge to avoid duplicates
            count += 1

        db.commit()
        logger.info(f"Successfully uploaded {count} billers")

        # Clean up temp file
        import os
        os.unlink(tmp_path)

        return {
            "success": True,
            "message": f"{count} biller records inserted successfully.",
        }

    except Exception as e:
        logger.error(f"Error uploading billers: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/seed-data/")
def seed_data(db: Session = Depends(get_db)):
    """
    Seed data from backup/temporary tables to main tables.
    Note: This endpoint requires source tables to exist.
    """
    logger.info("Seeding data from backup tables")

    try:
        # This is a placeholder - implement based on your actual data migration needs
        # Example: Copy from BanksIFSCSCopied to BanksIFSCS

        # For now, just return a message
        return {
            "success": True,
            "message": "Data seeding completed. Implement specific migration logic as needed.",
        }

    except Exception as e:
        logger.error(f"Error seeding data: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": "1.0.0",
    }


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get database statistics."""
    try:
        stats = {
            "billers_count": db.query(models.Biller).count(),
            "banks_count": db.query(models.Banks).count(),
            "branches_count": db.query(models.BanksIFSCS).count(),
            "mdm_count": db.query(models.BillerMDM).count(),
            "transactions_count": db.query(models.BBPSTransactions).count(),
        }
        return {"success": True, "stats": stats}
    except Exception as e:
        logger.error(f"Error fetching stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
