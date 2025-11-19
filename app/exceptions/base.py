"""Base exceptions for BBPS microservice."""

from typing import Any, Dict, Optional


class BBPSException(Exception):
    """Base exception for BBPS microservice."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class BillerNotFoundException(BBPSException):
    """Raised when a biller is not found."""

    def __init__(self, biller_id: str):
        super().__init__(
            message=f"Biller with ID '{biller_id}' not found",
            status_code=404,
            details={"biller_id": biller_id},
        )


class BankNotFoundException(BBPSException):
    """Raised when a bank is not found."""

    def __init__(self, bank_name: str):
        super().__init__(
            message=f"Bank '{bank_name}' not found",
            status_code=404,
            details={"bank_name": bank_name},
        )


class TransactionException(BBPSException):
    """Raised when a transaction fails."""

    def __init__(self, message: str, transaction_ref: Optional[str] = None):
        super().__init__(
            message=message,
            status_code=400,
            details={"transaction_ref": transaction_ref} if transaction_ref else {},
        )


class PaymentException(BBPSException):
    """Raised when a payment fails."""

    def __init__(self, message: str, payment_details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=400,
            details=payment_details or {},
        )


class ValidationException(BBPSException):
    """Raised when validation fails."""

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(
            message=message,
            status_code=422,
            details={"field": field} if field else {},
        )
