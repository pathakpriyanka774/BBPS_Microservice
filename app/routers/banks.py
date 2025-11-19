"""Bank-related API endpoints."""

import logging
from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import schemas
from app.services.bank_service import bank_service
from app.exceptions import BankNotFoundException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/banks", tags=["Banks"])


@router.get("/", response_model=Dict)
def get_all_banks(db: Session = Depends(get_db)):
    """Retrieve all banks from the database."""
    logger.info("Fetching all banks")
    try:
        banks = bank_service.get_all_banks(db)
        return {
            "success": True,
            "records": [schemas.Bank.from_orm(bank) for bank in banks],
        }
    except Exception as e:
        logger.error(f"Error fetching banks: {e}", exc_info=True)
        return {
            "success": False,
            "message": "Something went wrong. Please try again later.",
        }


@router.post("/branches", response_model=Dict)
def get_bank_branches(
    bank: schemas.BankBranchIn,
    db: Session = Depends(get_db),
):
    """Retrieve bank branches by bank name."""
    logger.info(f"Fetching branches for bank: {bank.bankName}")
    try:
        branches = bank_service.get_bank_branches(db, bank.bankName)
        return {
            "success": True,
            "records": [schemas.BanksIFSCS.from_orm(branch) for branch in branches],
        }
    except Exception as e:
        logger.error(f"Error fetching branches: {e}", exc_info=True)
        return {
            "success": False,
            "message": "Something went wrong. Please try again later.",
        }


@router.get("/search/branches")
def search_branches(
    bank_name: str = None,
    ifsc: str = None,
    city: str = None,
    state: str = None,
    db: Session = Depends(get_db),
):
    """Search bank branches with filters."""
    logger.info(
        f"Searching branches - bank: {bank_name}, ifsc: {ifsc}, city: {city}, state: {state}"
    )
    try:
        branches = bank_service.search_branches(
            db, bank_name=bank_name, ifsc=ifsc, city=city, state=state
        )
        return {
            "success": True,
            "count": len(branches),
            "records": [schemas.BanksIFSCS.from_orm(branch) for branch in branches],
        }
    except Exception as e:
        logger.error(f"Error searching branches: {e}", exc_info=True)
        return {
            "success": False,
            "message": "Something went wrong. Please try again later.",
        }
