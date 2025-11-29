# """Biller-related API endpoints."""

# import logging
# from typing import List
# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session

# from app.core.database import get_db
# # from app.models import models
# import app.models.optimized_models as models

# from app.schemas import schemas
# from app.services.biller_service import biller_service
# from app.exceptions import BillerNotFoundException
# from app.core.auth import get_current_client

# logger = logging.getLogger(__name__)

# router = APIRouter(
#     prefix="/billers",
#     tags=["Billers"],
#     dependencies=[Depends(get_current_client)]  # <---- PROTECT ALL ROUTES
# )


# @router.get("/", response_model=List[models.Biller])
# def get_all_billers(db: Session = Depends(get_db)):
#     """Retrieve all billers from the database."""
#     logger.info("Fetching all billers")
#     return biller_service.get_all_billers(db)


# @router.post("/info")
# def get_biller_info(
#     biller: schemas.GetBillerInfoInput,
#     db: Session = Depends(get_db),
# ):
#     """Get specific biller information by ID."""
#     logger.info(f"Fetching biller info for ID: {biller.billerid}")
#     try:
#         biller_obj = biller_service.get_biller_by_id(db, biller.billerid)
#         return biller_obj
#     except BillerNotFoundException as e:
#         raise HTTPException(status_code=404, detail=e.message)


# @router.post("/mdm")
# def get_biller_mdm(
#     biller: schemas.GetBillerInfoInput,
#     db: Session = Depends(get_db),
# ):
#     """Get biller MDM (Master Data Management) information."""
#     logger.info(f"Fetching MDM for biller ID: {biller.billerid}")
#     try:
#         mdm_data = biller_service.get_biller_mdm(db, biller.billerid)
#         return mdm_data
#     except BillerNotFoundException as e:
#         raise HTTPException(status_code=404, detail=e.message)
#     except Exception as e:
#         logger.error(f"Error fetching MDM: {e}", exc_info=True)
#         raise HTTPException(status_code=500, detail=str(e))


# @router.get("/by-category/")
# def get_billers_by_category(
#     category: str,
#     db: Session = Depends(get_db),
# ):
#     """Get all billers filtered by category."""
#     logger.info(f"Fetching billers for category: {category}")
#     billers = biller_service.get_billers_by_category(db, category)
#     return billers


# @router.get("/categories/", response_model=List[str])
# def get_biller_categories(db: Session = Depends(get_db)):
#     """Get all distinct biller categories."""
#     logger.info("Fetching all biller categories")
#     categories = biller_service.get_all_categories(db)
#     return categories


# @router.get("/mdm/fetch/{biller_id}")
# def fetch_single_mdm(
#     biller_id: str,
#     db: Session = Depends(get_db),
# ):
#     """Fetch MDM data from BBPS API for a single biller."""
#     logger.info(f"Fetching MDM from BBPS API for biller: {biller_id}")
#     try:
#         mdm_data = biller_service.get_biller_mdm(db, biller_id)
#         return {"success": True, "data": mdm_data}
#     except Exception as e:
#         logger.error(f"Error fetching MDM: {e}", exc_info=True)
#         raise HTTPException(status_code=500, detail=str(e))


# @router.get("/mdm/update-category/{category}")
# def update_mdm_by_category(
#     category: str,
#     db: Session = Depends(get_db),
# ):
#     """Update MDM data for all billers in a category."""
#     logger.info(f"Updating MDM for category: {category}")
#     try:
#         count = biller_service.update_mdm_by_category(db, category)
#         return {
#             "success": True,
#             "message": f"MDM data updated successfully for {count} billers",
#         }
#     except Exception as e:
#         logger.error(f"Error updating MDM: {e}", exc_info=True)
#         raise HTTPException(status_code=500, detail=str(e))
