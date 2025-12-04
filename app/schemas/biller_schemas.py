"""Pydantic schemas for biller CSV upload and management."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class CategoryBase(BaseModel):
    """Base category schema."""

    category_name: str = Field(..., max_length=255)
    category_code: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    """Schema for creating a category."""

    pass


class CategoryResponse(CategoryBase):
    """Schema for category response."""

    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class BillerBase(BaseModel):
    """Base biller schema."""

    blr_id: str = Field(..., max_length=50)
    blr_name: str = Field(..., max_length=255)
    blr_coverage: Optional[str] = Field(None, max_length=255)


class BillerCreate(BillerBase):
    """Schema for creating a biller."""

    category_id: int


class BillerWithCategory(BillerBase):
    """Biller with category information."""

    id: int
    category_id: int
    category_name: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    last_synced_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class BillerCSVRow(BaseModel):
    """Schema for a row in the CSV file."""

    blr_id: str = Field(..., description="Unique biller ID")
    blr_name: str = Field(..., description="Biller name")
    blr_category_name: str = Field(..., description="Category name")
    blr_coverage: Optional[str] = Field(None, description="Coverage area")


class CSVUploadResponse(BaseModel):
    """Response schema for CSV upload."""

    success: bool
    message: str
    statistics: dict
    categories_processed: List[str]
    billers_added: int
    billers_updated: int
    billers_deactivated: int
    total_active_billers: int
    errors: Optional[List[str]] = None
    processing_time: float


class BillerListResponse(BaseModel):
    """Response schema for biller list."""

    success: bool
    total: int
    active: int
    inactive: int
    billers: List[dict]





# ============================================
# Biller Configuration Schemas (from BBPS MDM)
# ============================================


class BillerInputParamSchema(BaseModel):
    """Schema for biller input parameter."""

    param_name: str = Field(..., description="Parameter name")
    data_type: Optional[str] = Field(None, description="Data type (ALPHANUMERIC, NUMERIC, etc.)")
    is_optional: Optional[bool] = Field(None, description="Whether parameter is optional")
    min_length: Optional[int] = Field(None, description="Minimum length")
    max_length: Optional[int] = Field(None, description="Maximum length")
    regex: Optional[str] = Field(None, description="Validation regex pattern")
    visibility: Optional[str] = Field(None, description="Visibility (Visible, Hidden)")
    param_values: Optional[List[str]] = Field(None, description="Allowed values")

    model_config = ConfigDict(from_attributes=True)


class BillerPaymentChannelSchema(BaseModel):
    """Schema for biller payment channel."""

    payment_channel_name: str = Field(..., description="Channel name (INT, BNKBRNCH, AGT, ATM, etc.)")
    min_amount: Optional[float] = Field(None, description="Minimum payment amount")
    max_amount: Optional[float] = Field(None, description="Maximum payment amount")

    model_config = ConfigDict(from_attributes=True)


class BillerPaymentModeSchema(BaseModel):
    """Schema for biller payment mode."""

    payment_mode: str = Field(..., description="Payment mode (Internet Banking, Debit Card, etc.)")
    min_amount: Optional[float] = Field(None, description="Minimum payment amount")
    max_amount: Optional[float] = Field(None, description="Maximum payment amount")

    model_config = ConfigDict(from_attributes=True)


class BillerConfigurationCreate(BaseModel):
    """Schema for creating/updating biller configuration."""

    biller_id: str = Field(..., max_length=14, description="Unique biller ID (14 chars)")
    biller_name: Optional[str] = Field(None, max_length=255)
    biller_category: Optional[str] = Field(None, max_length=100)
    biller_adhoc: Optional[bool] = Field(None, description="Accepts ad-hoc payments")
    biller_coverage: Optional[str] = Field(None, description="IND, State/UT, City/District")
    biller_description: Optional[str] = None
    biller_fetch_requirement: Optional[str] = Field(None, description="MANDATORY, OPTIONAL, NOT_SUPPORTED")
    biller_payment_exactness: Optional[str] = Field(None, description="Exact, Exact and above, Exact and below")
    biller_support_bill_validation: Optional[str] = Field(None, description="MANDATORY, OPTIONAL, NOT_SUPPORTED")
    support_pending_status: Optional[bool] = Field(None, description="Support pending status")
    support_deemed: Optional[bool] = Field(None, description="Support deemed payment")
    biller_timeout: Optional[int] = Field(None, description="Timeout in seconds")
    biller_amount_options: Optional[str] = None
    recharge_amount_in_validation_request: Optional[str] = None
    plan_mdm_requirement: Optional[str] = Field(None, description="MANDATORY, OPTIONAL, NOT_SUPPORTED")
    biller_additional_info: Optional[dict] = None
    biller_additional_info_payment: Optional[dict] = None
    plan_additional_info: Optional[dict] = None

    # Related data
    input_params: Optional[List[BillerInputParamSchema]] = Field(None, description="Input parameters")
    payment_channels: Optional[List[BillerPaymentChannelSchema]] = Field(None, description="Payment channels")
    payment_modes: Optional[List[BillerPaymentModeSchema]] = Field(None, description="Payment modes")


class BillerConfigurationResponse(BaseModel):
    """Schema for biller configuration response."""

    id: int
    biller_id: str
    biller_name: Optional[str] = None
    biller_category: Optional[str] = None
    biller_adhoc: Optional[bool] = None
    biller_coverage: Optional[str] = None
    biller_description: Optional[str] = None
    biller_fetch_requirement: Optional[str] = None
    biller_payment_exactness: Optional[str] = None
    biller_support_bill_validation: Optional[str] = None
    support_pending_status: Optional[bool] = None
    support_deemed: Optional[bool] = None
    biller_timeout: Optional[int] = None
    biller_amount_options: Optional[str] = None
    recharge_amount_in_validation_request: Optional[str] = None
    plan_mdm_requirement: Optional[str] = None
    biller_additional_info: Optional[dict] = None
    biller_additional_info_payment: Optional[dict] = None
    plan_additional_info: Optional[dict] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # Related data
    input_params: List[BillerInputParamSchema] = []
    payment_channels: List[BillerPaymentChannelSchema] = []
    payment_modes: List[BillerPaymentModeSchema] = []

    model_config = ConfigDict(from_attributes=True)


class BillerConfigurationListResponse(BaseModel):
    """Response schema for biller configuration list."""

    success: bool
    total: int
    skip: int
    limit: int
    data: List[BillerConfigurationResponse]
    
    
    

class BillerInfoForUIResponse(BaseModel):
    """
    Schema for biller information optimized for fintech app UI.
    Provides user-friendly field names and formatted data.
    """

    # Basic biller info
    billerId: str = Field(..., description="Unique 14-character biller ID")
    billerName: str = Field(..., description="Display name of the biller")
    billerCategory: Optional[str] = Field(None, description="Category (Electricity, Mobile, etc.)")
    billerCoverage: Optional[str] = Field(None, description="Coverage area (IND, State, City)")
    billerDescription: Optional[str] = Field(None, description="Description of the biller")
    billerImage: Optional[str] = Field(None, description="Base64 image or URL")

    # User-friendly feature flags
    doesSupportUserInput: bool = Field(..., description="Whether biller accepts ad-hoc (custom) payment amounts")
    doesSupportBillFetch: bool = Field(..., description="Whether biller supports bill fetch before payment")
    isBillFetchMandatory: bool = Field(..., description="Whether bill fetch is mandatory before payment")
    doesSupportBillValidation: bool = Field(..., description="Whether biller supports bill validation API")
    isBillValidationMandatory: bool = Field(..., description="Whether bill validation is mandatory")

    # Payment configuration
    paymentExactness: Optional[str] = Field(None, description="Payment exactness requirement")
    supportsPendingStatus: Optional[bool] = Field(None, description="Supports pending transaction status")
    supportsDeemedPayment: Optional[bool] = Field(None, description="Supports deemed payment")
    billerTimeout: Optional[int] = Field(None, description="Timeout in seconds for biller response")

    # Plan support
    supportsPlanFetch: bool = Field(..., description="Whether biller supports plan/tariff fetch")
    isPlanFetchMandatory: bool = Field(..., description="Whether plan fetch is mandatory")

    # Input parameters for the biller (parsed from XML)
    inputParams: List[dict] = Field(default=[], description="Input parameters required for bill fetch/payment")

    # Payment options (parsed from XML)
    paymentChannels: List[dict] = Field(default=[], description="Supported payment channels with limits")
    paymentModes: List[dict] = Field(default=[], description="Supported payment modes with limits")

    # Additional configuration
    amountOptions: Optional[str] = Field(None, description="Available amount options")
    additionalInfo: Optional[dict] = Field(None, description="Additional biller information")

    # Metadata
    createdAt: Optional[datetime] = Field(None, description="Configuration creation timestamp")
    updatedAt: Optional[datetime] = Field(None, description="Configuration last update timestamp")

    model_config = ConfigDict(from_attributes=True)