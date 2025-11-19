# """
# Updated models with separate Category table and is_active field.
# Optimized for PostgreSQL with proper relationships.
# """

# import pytz
# from datetime import datetime
# from sqlalchemy import (
#     Boolean,
#     Column,
#     Integer,
#     String,
#     Text,
#     ForeignKey,
#     DateTime,
#     Index,
# )
# from sqlalchemy.orm import relationship
# from app.core.database import Base

# IST = pytz.timezone("Asia/Kolkata")


# def get_ist_time():
#     """Get current time in IST timezone."""
#     return datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)


# class Category(Base):
#     """
#     Biller categories (normalized table).
#     Separate table to avoid duplication and enable easy category management.
#     """

#     __tablename__ = "categories"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     category_name = Column(String(255), unique=True, nullable=False, index=True)
#     category_code = Column(String(50), unique=True, index=True)  # e.g., ELECTRICITY, WATER
#     description = Column(Text)
#     is_active = Column(Boolean, default=True, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time, nullable=False)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Relationship to billers
#     billers = relationship("Biller", back_populates="category")

#     __table_args__ = (
#         Index("ix_category_name", "category_name"),
#         Index("ix_category_active", "is_active", "category_name"),
#     )

#     def __repr__(self):
#         return f"<Category(id={self.id}, name='{self.category_name}')>"


# class Biller(Base):
#     """
#     Billers with category relationship and is_active tracking.
#     Optimized with composite indexes for fast queries.
#     """

#     __tablename__ = "billers_v2"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     blr_id = Column(String(50), unique=True, nullable=False, index=True)
#     blr_name = Column(String(255), nullable=False)
#     category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
#     blr_coverage = Column(String(255))

#     # Active status tracking
#     is_active = Column(Boolean, default=True, nullable=False, index=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time, nullable=False)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)
#     last_synced_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Relationship to category
#     category = relationship("Category", back_populates="billers")

#     __table_args__ = (
#         Index("ix_biller_id", "blr_id"),
#         Index("ix_biller_name", "blr_name"),
#         Index("ix_biller_category", "category_id"),
#         Index("ix_biller_active", "is_active"),
#         Index("ix_biller_category_active", "category_id", "is_active", "blr_name"),  # Composite
#     )

#     def __repr__(self):
#         return f"<Biller(id={self.id}, blr_id='{self.blr_id}', name='{self.blr_name}', active={self.is_active})>"
