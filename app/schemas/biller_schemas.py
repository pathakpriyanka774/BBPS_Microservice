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
