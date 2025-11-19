"""Bank business logic service."""

import logging
from typing import List
from sqlalchemy.orm import Session

from app.models import models
from app.exceptions import BankNotFoundException

logger = logging.getLogger(__name__)


class BankService:
    """Service for bank-related business logic."""

    @staticmethod
    def get_all_banks(db: Session) -> List[models.Banks]:
        """Get all banks from database."""
        return db.query(models.Banks).order_by(
            models.Banks.priority.desc(),
            models.Banks.bankName
        ).all()

    @staticmethod
    def get_bank_by_name(db: Session, bank_name: str) -> models.Banks:
        """
        Get bank by name.

        Raises:
            BankNotFoundException: If bank not found
        """
        bank = (
            db.query(models.Banks)
            .filter(models.Banks.bankName == bank_name)
            .first()
        )
        if not bank:
            raise BankNotFoundException(bank_name)
        return bank

    @staticmethod
    def get_bank_branches(db: Session, bank_name: str) -> List[models.BanksIFSCS]:
        """Get all branches for a specific bank."""
        branches = (
            db.query(models.BanksIFSCS)
            .filter(models.BanksIFSCS.bankName == bank_name)
            .all()
        )
        return branches

    @staticmethod
    def search_branches(
        db: Session,
        bank_name: Optional[str] = None,
        ifsc: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
    ) -> List[models.BanksIFSCS]:
        """
        Search bank branches with filters.

        Args:
            bank_name: Filter by bank name
            ifsc: Filter by IFSC code
            city: Filter by city
            state: Filter by state

        Returns:
            List of matching branches
        """
        query = db.query(models.BanksIFSCS)

        if bank_name:
            query = query.filter(models.BanksIFSCS.bankName == bank_name)
        if ifsc:
            query = query.filter(models.BanksIFSCS.ifsc.like(f"%{ifsc}%"))
        if city:
            query = query.filter(
                (models.BanksIFSCS.city1.like(f"%{city}%")) |
                (models.BanksIFSCS.city2.like(f"%{city}%"))
            )
        if state:
            query = query.filter(models.BanksIFSCS.state.like(f"%{state}%"))

        return query.all()


# Singleton instance
bank_service = BankService()
