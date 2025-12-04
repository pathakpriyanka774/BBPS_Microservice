# """
# Optimized PostgreSQL models with proper indexing for fast queries.
# Use these models for best performance with async PostgreSQL.
# """

# from decimal import Decimal
# import pytz
# from datetime import datetime
# from sqlalchemy import (
#     TIMESTAMP,
#     Boolean,
#     Column,
#     Integer,
#     String,
#     Text,
#     func,
#     ForeignKey,
#     DateTime,
#     Numeric,
#     Index,
# )
# from sqlalchemy.dialects.postgresql import JSONB
# from app.core.database import Base

# # IST timezone
# IST = pytz.timezone("Asia/Kolkata")


# def get_ist_time():
#     """Get current time in IST timezone (naive datetime for PostgreSQL compatibility)."""
#     # Convert UTC to IST and remove timezone info for TIMESTAMP WITHOUT TIME ZONE
#     ist_time = datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
#     return ist_time.replace(tzinfo=None)  # Return naive datetime


# class Biller(Base):
#     """Biller master data with optimized indexes."""

#     __tablename__ = "billers"

#     blr_id = Column(String(50), primary_key=True)
#     blr_name = Column(String(255), nullable=False)
#     blr_alias_name = Column(String(255), nullable=False)
#     blr_category_name = Column(String(255), nullable=False)
#     blr_coverage = Column(String(255))
#     blr_image= Column(Text)

#     # Composite index for category + name queries
#     __table_args__ = (
#         Index("ix_biller_category_name", "blr_category_name", "blr_name"),
#         Index("ix_biller_name_search", "blr_name"),  # For name searches
#     )


# class BillerMDM(Base):
#     """Biller MDM with PostgreSQL optimizations."""

#     __tablename__ = "biller_mdm"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     blr_id = Column(String(50), nullable=False)
#     category = Column(String(255), nullable=False)
#     mdm_xml = Column(Text)
#     image_base64 = Column(Text)
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Composite index for biller + category lookups
#     __table_args__ = (
#         Index("ix_mdm_biller_id", "blr_id"),
#         Index("ix_mdm_category", "category"),
#         Index("ix_mdm_biller_category", "blr_id", "category"),  # Composite
#     )


# class BillerDetails(Base):
#     """Detailed biller information parsed from MDM XML."""

#     __tablename__ = "biller_details"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     blr_id = Column(String(50), nullable=False, unique=True)

#     # Basic biller info
#     biller_name = Column(String(255), nullable=True)
#     biller_alias_name = Column(String(255), nullable=True)
#     biller_category = Column(String(255), nullable=True)
#     biller_description = Column(Text, nullable=True)

#     # Biller configuration flags
#     biller_adhoc = Column(String(10), nullable=True)  # true/false
#     biller_coverage = Column(String(50), nullable=True)  # IND, etc.
#     biller_fetch_requirement = Column(String(50), nullable=True)  # NOT_SUPPORTED, MANDATORY, etc.
#     biller_payment_exactness = Column(String(100), nullable=True)
#     biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, NOT_SUPPORTED
#     support_pending_status = Column(String(10), nullable=True)  # Yes/No
#     support_deemed = Column(String(10), nullable=True)  # Yes/No
#     biller_status = Column(String(50), nullable=True)  # ACTIVE, INACTIVE
#     biller_timeout = Column(Integer, nullable=True)  # timeout in seconds

#     # Amount options
#     biller_amount_options = Column(String(255), nullable=True)
#     recharge_amount_in_validation_request = Column(String(255), nullable=True)

#     # Plan related
#     plan_mdm_requirement = Column(String(50), nullable=True)  # NOT_SUPPORTED, MANDATORY
#     biller_response_type = Column(String(50), nullable=True)  # SINGLE, MULTIPLE

#     # XML fields for complex structures
#     biller_input_params_xml = Column(Text, nullable=True)
#     biller_additional_info_xml = Column(Text, nullable=True)
#     biller_payment_modes_xml = Column(Text, nullable=True)
#     biller_payment_channels_xml = Column(Text, nullable=True)
#     biller_additional_info_payment_xml = Column(Text, nullable=True)
#     plan_additional_info_xml = Column(Text, nullable=True)
#     biller_plan_response_params_xml = Column(Text, nullable=True)

#     # Fee information
#     interchange_fee_xml = Column(Text, nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_biller_details_blr_id", "blr_id"),
#         Index("ix_biller_details_category", "biller_category"),
#         Index("ix_biller_details_status", "biller_status"),
#     )


# class Banks(Base):
#     """Banks master with priority sorting."""

#     __tablename__ = "banks_list"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255), nullable=False)
#     status = Column(Boolean, default=True, nullable=False)
#     bankImage = Column(Text)
#     priority = Column(Boolean, default=False, nullable=False)
#     stored_date = Column(DateTime, default=get_ist_time)

#     # Composite index for active banks with priority
#     __table_args__ = (
#         Index("ix_bank_name", "bankName"),
#         Index("ix_bank_status_priority", "status", "priority", "bankName"),
#     )


# class BanksIFSCS(Base):
#     """Bank IFSC codes with location indexes."""

#     __tablename__ = "banks_ifscs"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255), nullable=False)
#     branch = Column(String(255))
#     ifsc = Column(String(255), unique=True, nullable=False)
#     city1 = Column(String(255))
#     city2 = Column(String(255))
#     state = Column(String(255))
#     stdcode = Column(String(255))
#     phone = Column(String(255))
#     address = Column(Text)
#     stored_date = Column(DateTime, default=get_ist_time)

#     # Optimized indexes for location-based queries
#     __table_args__ = (
#         Index("ix_ifsc_code", "ifsc"),  # Primary lookup
#         Index("ix_ifsc_bank", "bankName"),
#         Index("ix_ifsc_bank_city", "bankName", "city1"),  # Common query
#         Index("ix_ifsc_bank_state", "bankName", "state"),
#         Index("ix_ifsc_location", "state", "city1"),  # Location search
#     )


# class BillFetchedByUser(Base):
#     """Bill fetch history with user tracking."""

#     __tablename__ = "bill_fetched_by_user"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     fetched_by = Column(String(50), nullable=False)
#     mobile_number = Column(String(50), nullable=False)
#     reference_no = Column(String(50), nullable=False)
#     blr_id = Column(String(50), nullable=False)
#     category = Column(String(255))
#     bill_response_xml = Column(Text)
#     last_fetched_at = Column(DateTime, default=get_ist_time, nullable=False)

#     # Composite indexes for user bill history queries
#     __table_args__ = (
#         Index("ix_bill_fetch_user", "fetched_by"),
#         Index("ix_bill_fetch_mobile", "mobile_number"),
#         Index("ix_bill_fetch_ref", "reference_no"),
#         Index("ix_bill_fetch_user_date", "fetched_by", "last_fetched_at"),
#         Index("ix_bill_fetch_biller_user", "blr_id", "fetched_by"),
#     )


# class Users(Base):
#     """BBPS client users with KYC tracking."""

#     __tablename__ = "bbps_clients"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client_id = Column(String(50), unique=True, nullable=False)
#     client_name = Column(String(255))
#     client_company_name = Column(String(255))
#     client_contact_no = Column(String(50))
#     client_password = Column(Text)
#     client_address = Column(Text)
#     is_online__aadharkyc_enabled = Column(String(50))
#     is_online__pan_kyc_enabled = Column(String(50))
#     is_fingerprint_enabled = Column(Boolean, default=False)
#     client_ip = Column(String(50))
#     is_blocked = Column(Boolean, default=False, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time, nullable=False)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes for client lookups and filtering
#     __table_args__ = (
#         Index("ix_client_id", "client_id"),
#         Index("ix_client_name", "client_name"),
#         Index("ix_client_contact", "client_contact_no"),
#         Index("ix_client_active", "is_blocked", "created_at"),
#     )


# class ClientRecharges(Base):
#     """Client wallet top-ups."""

#     __tablename__ = "client_topups"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     topup_by = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     amount = Column(Numeric(18, 2), nullable=False)
#     reference_number = Column(String(100))
#     recharge_date = Column(DateTime, default=get_ist_time, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time)

#     # Indexes for client recharge history
#     __table_args__ = (
#         Index("ix_topup_client", "topup_by"),
#         Index("ix_topup_date", "recharge_date"),
#         Index("ix_topup_client_date", "topup_by", "recharge_date"),
#     )


# class BBPSTransactions(Base):
#     """BBPS payment transactions with full tracking."""

#     __tablename__ = "bbps_transactions"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     biller_id = Column(String(50), nullable=False)
#     biller_name = Column(String(255))
#     category = Column(String(255))
#     mobile_number = Column(String(50))
#     customer_name = Column(String(255))
#     amount = Column(Numeric(18, 2), nullable=False)

#     # Reference numbers
#     sent_reference_no = Column(String(100))
#     internal_reference_no = Column(String(100))
#     approval_reference_no = Column(String(100))
#     txn_reference_no = Column(String(100))

#     # Status tracking
#     status = Column(String(50), nullable=False)  # SUCCESS, FAILED, PENDING
#     payment_mode = Column(String(50))

#     # XML responses
#     request_xml = Column(Text)
#     response_xml = Column(Text)

#     # Timestamps
#     transaction_date = Column(DateTime, default=get_ist_time, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Comprehensive indexes for transaction queries
#     __table_args__ = (
#         Index("ix_txn_client", "client"),
#         Index("ix_txn_biller", "biller_id"),
#         Index("ix_txn_status", "status"),
#         Index("ix_txn_date", "transaction_date"),
#         Index("ix_txn_client_date", "client", "transaction_date"),
#         Index("ix_txn_client_status", "client", "status"),
#         Index("ix_txn_sent_ref", "sent_reference_no"),
#         Index("ix_txn_approval_ref", "approval_reference_no"),
#         Index("ix_txn_txn_ref", "txn_reference_no"),
#         Index("ix_txn_mobile", "mobile_number"),
#         # Composite index for dashboard queries
#         Index("ix_txn_dashboard", "client", "status", "transaction_date"),
#     )


# class TransactionsErrors(Base):
#     """Failed transaction error logging."""

#     __tablename__ = "bbps_transactions_errors"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"))
#     biller_id = Column(String(50))
#     error_message = Column(Text)
#     error_code = Column(String(50))
#     request_xml = Column(Text)
#     response_xml = Column(Text)
#     error_date = Column(DateTime, default=get_ist_time, nullable=False)

#     # Indexes for error analysis
#     __table_args__ = (
#         Index("ix_err_client", "client"),
#         Index("ix_err_biller", "biller_id"),
#         Index("ix_err_code", "error_code"),
#         Index("ix_err_date", "error_date"),
#     )


# class GenerateReferenceNo(Base):
#     """Reference number generation tracking."""

#     __tablename__ = "generated_reference_no"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     reference_no = Column(String(50), unique=True, nullable=False)
#     generated_at = Column(DateTime, default=get_ist_time, nullable=False)

#     # Index for uniqueness check
#     __table_args__ = (Index("ix_ref_no", "reference_no"),)


# # class BillerConfiguration(Base):
# #     """
# #     Biller configuration from BBPS MDM (Master Data Management).
# #     Stores all biller info fields as per BBPS API Integration Document.
# #     """

# #     __tablename__ = "biller_configuration"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     biller_id = Column(String(14), unique=True, nullable=False, index=True)

# #     # Basic biller info
# #     biller_name = Column(String(255), nullable=True)
# #     biller_category = Column(String(100), nullable=True)
# #     biller_adhoc = Column(Boolean, nullable=True)  # true/false - accepts ad-hoc payments
# #     biller_coverage = Column(String(50), nullable=True)  # IND, State/UT, City/District
# #     biller_description = Column(Text, nullable=True)

# #     # Fetch and validation requirements
# #     biller_fetch_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED
# #     biller_payment_exactness = Column(String(50), nullable=True)  # Exact, Exact and above, Exact and below
# #     biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

# #     # Support flags
# #     support_pending_status = Column(Boolean, nullable=True)  # Yes/No
# #     support_deemed = Column(Boolean, nullable=True)  # Yes/No

# #     # Timeout and amount options
# #     biller_timeout = Column(Integer, nullable=True)  # timeout in seconds
# #     biller_amount_options = Column(String(255), nullable=True)

# #     # Recharge and plan info
# #     recharge_amount_in_validation_request = Column(String(50), nullable=True)
# #     plan_mdm_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

# #     # Additional info (stored as JSON/Text for flexibility)
# #     biller_additional_info = Column(JSONB, nullable=True)
# #     biller_additional_info_payment = Column(JSONB, nullable=True)
# #     plan_additional_info = Column(JSONB, nullable=True)

# #     # Timestamps
# #     created_at = Column(DateTime, default=get_ist_time)
# #     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

# #     # Indexes
# #     __table_args__ = (
# #         Index("ix_biller_config_category", "biller_category"),
# #         Index("ix_biller_config_coverage", "biller_coverage"),
# #         Index("ix_biller_config_fetch_req", "biller_fetch_requirement"),
# #     )


# class BillerConfiguration(Base):
#     """
#     Biller configuration from BBPS MDM (Master Data Management).
#     Stores all biller info fields as per BBPS API Integration Document.
#     """

#     __tablename__ = "biller_configuration"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     biller_id = Column(String(14), unique=True, nullable=False, index=True)

#     # Basic biller info
#     biller_name = Column(String(255), nullable=True)
#     biller_category = Column(String(100), nullable=True)
#     biller_adhoc = Column(Boolean, nullable=True)  # true/false - accepts ad-hoc payments
#     biller_coverage = Column(String(50), nullable=True)  # IND, State/UT, City/District
#     biller_description = Column(Text, nullable=True)

#     # Fetch and validation requirements
#     biller_fetch_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED
#     biller_payment_exactness = Column(String(50), nullable=True)  # Exact, Exact and above, Exact and below
#     biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

#     # Support flags
#     support_pending_status = Column(Boolean, nullable=True)  # Yes/No
#     support_deemed = Column(Boolean, nullable=True)  # Yes/No

#     # Timeout and amount options
#     biller_timeout = Column(Integer, nullable=True)  # timeout in seconds
#     biller_amount_options = Column(String(255), nullable=True)

#     # Recharge and plan info
#     recharge_amount_in_validation_request = Column(String(50), nullable=True)
#     plan_mdm_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

#     # Additional info (stored as JSON/Text for flexibility)
#     biller_additional_info = Column(JSONB, nullable=True)
#     biller_additional_info_payment = Column(JSONB, nullable=True)
#     plan_additional_info = Column(JSONB, nullable=True)

#     # Store raw XML for complex nested structures
#     biller_input_params_xml = Column(Text, nullable=True)
#     biller_payment_channels_xml = Column(Text, nullable=True)
#     biller_payment_modes_xml = Column(Text, nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_biller_config_category", "biller_category"),
#         Index("ix_biller_config_coverage", "biller_coverage"),
#         Index("ix_biller_config_fetch_req", "biller_fetch_requirement"),
#     )



# class BillerInputParam(Base):
#     """
#     Biller input parameters from BBPS MDM.
#     Stores the input parameters required for bill fetch/payment.
#     """

#     __tablename__ = "biller_input_params"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

#     # Parameter details
#     param_name = Column(String(100), nullable=False)
#     data_type = Column(String(50), nullable=True)  # ALPHANUMERIC, NUMERIC, etc.
#     is_optional = Column(Boolean, nullable=True)
#     min_length = Column(Integer, nullable=True)
#     max_length = Column(Integer, nullable=True)
#     regex = Column(String(500), nullable=True)
#     visibility = Column(String(50), nullable=True)  # Visible, Hidden
#     param_values = Column(JSONB, nullable=True)  # List of allowed values

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_input_param_biller_id", "biller_id"),
#         Index("ix_input_param_name", "param_name"),
#     )


# class BillerPaymentChannel(Base):
#     """
#     Biller payment channels from BBPS MDM.
#     Stores supported payment channels with min/max amounts.
#     """

#     __tablename__ = "biller_payment_channels"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

#     # Payment channel details
#     payment_channel_name = Column(String(100), nullable=False)  # INT, BNKBRNCH, AGT, ATM, etc.
#     min_amount = Column(Numeric(18, 2), nullable=True)
#     max_amount = Column(Numeric(18, 2), nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_payment_channel_biller_id", "biller_id"),
#         Index("ix_payment_channel_name", "payment_channel_name"),
#     )


# class BillerPaymentMode(Base):
#     """
#     Biller payment modes from BBPS MDM.
#     Stores supported payment modes (Internet Banking, Debit Card, etc.).
#     """

#     __tablename__ = "biller_payment_modes"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

#     # Payment mode details
#     payment_mode = Column(String(100), nullable=False)  # Internet Banking, Debit Card, etc.
#     min_amount = Column(Numeric(18, 2), nullable=True)
#     max_amount = Column(Numeric(18, 2), nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_payment_mode_biller_id", "biller_id"),
#         Index("ix_payment_mode_name", "payment_mode"),
#     )


# class BillFetchHistory(Base):
#     """
#     Bill fetch history for tracking and auditing.
#     Stores all bill fetch requests with user, app provider, and input params.
#     """

#     __tablename__ = "bill_fetch_history"

#     id = Column(Integer, primary_key=True, autoincrement=True)

#     # App and user tracking
#     app_provider = Column(String(50), nullable=False)  # LCR, ODH, etc. (company name)
#     fetched_by_user = Column(String(100), nullable=False)  # User ID who initiated fetch
#     reference_no = Column(String(100), nullable=False)  # User-supplied reference number
#     bbps_request_id = Column(String(100), nullable=True)  # BBPS-generated request ID (must be used in bill payment)


#     # Biller info
#     biller_id = Column(String(50), nullable=False)
#     biller_name = Column(String(255), nullable=True)
#     biller_category = Column(String(100), nullable=True)

#     # Customer info
#     customer_mobile = Column(String(20), nullable=True)

#     # Input parameters stored as JSON
#     input_params_json = Column(JSONB, nullable=True)

#     # Request/Response tracking
#     request_xml = Column(Text, nullable=True)
#     response_xml = Column(Text, nullable=True)

#     # Bill response data
#     response_code = Column(String(10), nullable=True)
#     response_reason = Column(String(255), nullable=True)
#     bill_amount = Column(Numeric(18, 2), nullable=True)
#     bill_date = Column(String(50), nullable=True)
#     bill_number = Column(String(100), nullable=True)
#     bill_period = Column(String(100), nullable=True)
#     customer_name = Column(String(255), nullable=True)
#     due_date = Column(String(50), nullable=True)

#     # Additional response info stored as JSON
#     additional_info_json = Column(JSONB, nullable=True)
#     additional_info_xml = Column(Text, nullable=True) 
#     amount_options_json = Column(JSONB, nullable=True)

#     # Status
#     status = Column(String(20), nullable=False, default="PENDING")  # PENDING, SUCCESS, FAILED
#     error_message = Column(Text, nullable=True)

#     # Timestamps
#     fetched_at = Column(DateTime, default=get_ist_time, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time)

#     # Indexes for efficient querying
#     __table_args__ = (
#         Index("ix_bill_fetch_app_provider", "app_provider"),
#         Index("ix_bill_fetch_user", "fetched_by_user"),
#         Index("ix_bill_fetch_ref", "reference_no"),
#         Index("ix_bill_fetch_biller", "biller_id"),
#         Index("ix_bill_fetch_status", "status"),
#         Index("ix_bill_fetch_date", "fetched_at"),
#         Index("ix_bill_fetch_app_user", "app_provider", "fetched_by_user"),
#         Index("ix_bill_fetch_app_date", "app_provider", "fetched_at"),
#     )


# class PaidBillHistory(Base):
#     """
#     Paid bill history for tracking successful bill payments.
#     Stores payment details with due dates for alerting users about upcoming bills.
#     """

#     __tablename__ = "paid_bill_history"

#     id = Column(Integer, primary_key=True, autoincrement=True)

#     # App and user tracking
#     app_provider = Column(String(50), nullable=False)  # LCR, ODH, etc. (company name)
#     paid_by_user = Column(String(100), nullable=False)  # User ID who made the payment

#     # Biller info
#     biller_id = Column(String(50), nullable=False)
#     biller_name = Column(String(255), nullable=True)
#     biller_category = Column(String(100), nullable=True)

#     # Customer info
#     customer_mobile = Column(String(20), nullable=True)
#     customer_name = Column(String(255), nullable=True)
#     customer_email = Column(String(255), nullable=True)

#     # Input parameters stored as JSON (for re-fetching bills)
#     input_params_json = Column(JSONB, nullable=True)

#     # Bill details
#     bill_amount = Column(Numeric(18, 2), nullable=False)  # Amount paid in rupees
#     bill_number = Column(String(100), nullable=True)
#     bill_period = Column(String(100), nullable=True)
#     bill_date = Column(String(50), nullable=True)

#     # Due date tracking for alerts
#     due_date = Column(String(50), nullable=True)  # Original due date from bill
#     next_due_date = Column(DateTime, nullable=True)  # Calculated next due date for alerts
#     billing_cycle_days = Column(Integer, nullable=True)  # Billing cycle in days (30, 60, etc.)

#     # Payment details
#     payment_mode = Column(String(50), nullable=True)  # Cash, UPI, NetBanking, etc.
#     payment_date = Column(DateTime, default=get_ist_time, nullable=False)

#     # Transaction reference numbers
#     txn_reference_no = Column(String(100), nullable=True)  # BBPS transaction ref
#     approval_ref_no = Column(String(100), nullable=True)  # Approval reference
#     sent_reference_no = Column(String(100), nullable=True)  # Our reference

#     # Status
#     status = Column(String(20), nullable=False, default="SUCCESS")  # SUCCESS, REFUNDED

#     # Alert settings
#     alert_days_before = Column(Integer, nullable=True, default=5)  # Days before due to alert
#     alert_enabled = Column(Boolean, default=True)  # Whether to send alerts for this bill
#     last_alert_sent = Column(DateTime, nullable=True)  # Last time an alert was sent

#     # Additional info
#     additional_info_json = Column(JSONB, nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes for efficient querying
#     __table_args__ = (
#         Index("ix_paid_bill_app_provider", "app_provider"),
#         Index("ix_paid_bill_user", "paid_by_user"),
#         Index("ix_paid_bill_biller", "biller_id"),
#         Index("ix_paid_bill_category", "biller_category"),
#         Index("ix_paid_bill_mobile", "customer_mobile"),
#         Index("ix_paid_bill_payment_date", "payment_date"),
#         Index("ix_paid_bill_next_due", "next_due_date"),
#         Index("ix_paid_bill_alert", "alert_enabled", "next_due_date"),
#         Index("ix_paid_bill_app_user", "app_provider", "paid_by_user"),
#         Index("ix_paid_bill_app_biller", "app_provider", "biller_id"),
#         Index("ix_paid_bill_txn_ref", "txn_reference_no"),
#         # Composite index for due date alerts query
#         Index("ix_paid_bill_due_alert", "app_provider", "alert_enabled", "next_due_date"),
#     )































# # """
# # Optimized PostgreSQL models with proper indexing for fast queries.
# # Use these models for best performance with async PostgreSQL.
# # """

# # from decimal import Decimal
# # import pytz
# # from datetime import datetime
# # from sqlalchemy import (
# #     TIMESTAMP,
# #     Boolean,
# #     Column,
# #     Integer,
# #     String,
# #     Text,
# #     func,
# #     ForeignKey,
# #     DateTime,
# #     Numeric,
# #     Index,
# # )
# # from sqlalchemy.dialects.postgresql import JSONB
# # from app.core.database import Base

# # # IST timezone
# # IST = pytz.timezone("Asia/Kolkata")


# # # def get_ist_time():
# # #     """Get current time in IST timezone."""
# # #     return datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
# # def get_ist_time():
# #     """Get current time in IST timezone (naive datetime for PostgreSQL compatibility)."""
# #     # Convert UTC to IST and remove timezone info for TIMESTAMP WITHOUT TIME ZONE
# #     ist_time = datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
# #     return ist_time.replace(tzinfo=None)  # Return naive datetime

# # class Biller(Base):
# #     """Biller master data with optimized indexes."""

# #     __tablename__ = "billers"

# #     blr_id = Column(String(50), primary_key=True)
# #     blr_name = Column(String(255), nullable=False)
# #     blr_alias_name = Column(String(255), nullable=False)
# #     blr_category_name = Column(String(255), nullable=False)
# #     blr_coverage = Column(String(255))

# #     # Composite index for category + name queries
# #     __table_args__ = (
# #         Index("ix_biller_category_name", "blr_category_name", "blr_name"),
# #         Index("ix_biller_name_search", "blr_name"),  # For name searches
# #     )


# # class BillerMDM(Base):
# #     """Biller MDM with PostgreSQL optimizations."""

# #     __tablename__ = "biller_mdm"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     blr_id = Column(String(50), nullable=False)
# #     category = Column(String(255), nullable=False)
# #     mdm_xml = Column(Text)
# #     image_base64 = Column(Text)
# #     created_at = Column(DateTime, default=get_ist_time)
# #     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

# #     # Composite index for biller + category lookups
# #     __table_args__ = (
# #         Index("ix_mdm_biller_id", "blr_id"),
# #         Index("ix_mdm_category", "category"),
# #         Index("ix_mdm_biller_category", "blr_id", "category"),  # Composite
# #     )


# # class Banks(Base):
# #     """Banks master with priority sorting."""

# #     __tablename__ = "banks_list"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     bankName = Column(String(255), nullable=False)
# #     status = Column(Boolean, default=True, nullable=False)
# #     bankImage = Column(Text)
# #     priority = Column(Boolean, default=False, nullable=False)
# #     stored_date = Column(DateTime, default=get_ist_time)

# #     # Composite index for active banks with priority
# #     __table_args__ = (
# #         Index("ix_bank_name", "bankName"),
# #         Index("ix_bank_status_priority", "status", "priority", "bankName"),
# #     )


# # class BanksIFSCS(Base):
# #     """Bank IFSC codes with location indexes."""

# #     __tablename__ = "banks_ifscs"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     bankName = Column(String(255), nullable=False)
# #     branch = Column(String(255))
# #     ifsc = Column(String(255), unique=True, nullable=False)
# #     city1 = Column(String(255))
# #     city2 = Column(String(255))
# #     state = Column(String(255))
# #     stdcode = Column(String(255))
# #     phone = Column(String(255))
# #     address = Column(Text)
# #     stored_date = Column(DateTime, default=get_ist_time)

# #     # Optimized indexes for location-based queries
# #     __table_args__ = (
# #         Index("ix_ifsc_code", "ifsc"),  # Primary lookup
# #         Index("ix_ifsc_bank", "bankName"),
# #         Index("ix_ifsc_bank_city", "bankName", "city1"),  # Common query
# #         Index("ix_ifsc_bank_state", "bankName", "state"),
# #         Index("ix_ifsc_location", "state", "city1"),  # Location search
# #     )


# # class BillFetchedByUser(Base):
# #     """Bill fetch history with user tracking."""

# #     __tablename__ = "bill_fetched_by_user"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     fetched_by = Column(String(50), nullable=False)
# #     mobile_number = Column(String(50), nullable=False)
# #     reference_no = Column(String(50), nullable=False)
# #     blr_id = Column(String(50), nullable=False)
# #     category = Column(String(255))
# #     bill_response_xml = Column(Text)
# #     last_fetched_at = Column(DateTime, default=get_ist_time, nullable=False)

# #     # Composite indexes for user bill history queries
# #     __table_args__ = (
# #         Index("ix_bill_fetch_user", "fetched_by"),
# #         Index("ix_bill_fetch_mobile", "mobile_number"),
# #         Index("ix_bill_fetch_ref", "reference_no"),
# #         Index("ix_bill_fetch_user_date", "fetched_by", "last_fetched_at"),
# #         Index("ix_bill_fetch_biller_user", "blr_id", "fetched_by"),
# #     )


# # class Users(Base):
# #     """BBPS client users with KYC tracking."""

# #     __tablename__ = "bbps_clients"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     client_id = Column(String(50), unique=True, nullable=False)
# #     client_name = Column(String(255))
# #     client_company_name = Column(String(255))
# #     client_contact_no = Column(String(50))
# #     client_password = Column(Text)
# #     client_address = Column(Text)
# #     is_online__aadharkyc_enabled = Column(String(50))
# #     is_online__pan_kyc_enabled = Column(String(50))
# #     is_fingerprint_enabled = Column(Boolean, default=False)
# #     client_ip = Column(String(50))
# #     is_blocked = Column(Boolean, default=False, nullable=False)
# #     created_at = Column(DateTime, default=get_ist_time, nullable=False)
# #     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

# #     # Indexes for client lookups and filtering
# #     __table_args__ = (
# #         Index("ix_client_id", "client_id"),
# #         Index("ix_client_name", "client_name"),
# #         Index("ix_client_contact", "client_contact_no"),
# #         Index("ix_client_active", "is_blocked", "created_at"),
# #     )


# # class ClientRecharges(Base):
# #     """Client wallet top-ups."""

# #     __tablename__ = "client_topups"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     topup_by = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
# #     amount = Column(Numeric(18, 2), nullable=False)
# #     reference_number = Column(String(100))
# #     recharge_date = Column(DateTime, default=get_ist_time, nullable=False)
# #     created_at = Column(DateTime, default=get_ist_time)

# #     # Indexes for client recharge history
# #     __table_args__ = (
# #         Index("ix_topup_client", "topup_by"),
# #         Index("ix_topup_date", "recharge_date"),
# #         Index("ix_topup_client_date", "topup_by", "recharge_date"),
# #     )


# # class BBPSTransactions(Base):
# #     """BBPS payment transactions with full tracking."""

# #     __tablename__ = "bbps_transactions"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
# #     biller_id = Column(String(50), nullable=False)
# #     biller_name = Column(String(255))
# #     category = Column(String(255))
# #     mobile_number = Column(String(50))
# #     customer_name = Column(String(255))
# #     amount = Column(Numeric(18, 2), nullable=False)

# #     # Reference numbers
# #     sent_reference_no = Column(String(100))
# #     internal_reference_no = Column(String(100))
# #     approval_reference_no = Column(String(100))
# #     txn_reference_no = Column(String(100))

# #     # Status tracking
# #     status = Column(String(50), nullable=False)  # SUCCESS, FAILED, PENDING
# #     payment_mode = Column(String(50))

# #     # XML responses
# #     request_xml = Column(Text)
# #     response_xml = Column(Text)

# #     # Timestamps
# #     transaction_date = Column(DateTime, default=get_ist_time, nullable=False)
# #     created_at = Column(DateTime, default=get_ist_time)
# #     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

# #     # Comprehensive indexes for transaction queries
# #     __table_args__ = (
# #         Index("ix_txn_client", "client"),
# #         Index("ix_txn_biller", "biller_id"),
# #         Index("ix_txn_status", "status"),
# #         Index("ix_txn_date", "transaction_date"),
# #         Index("ix_txn_client_date", "client", "transaction_date"),
# #         Index("ix_txn_client_status", "client", "status"),
# #         Index("ix_txn_sent_ref", "sent_reference_no"),
# #         Index("ix_txn_approval_ref", "approval_reference_no"),
# #         Index("ix_txn_txn_ref", "txn_reference_no"),
# #         Index("ix_txn_mobile", "mobile_number"),
# #         # Composite index for dashboard queries
# #         Index("ix_txn_dashboard", "client", "status", "transaction_date"),
# #     )


# # class TransactionsErrors(Base):
# #     """Failed transaction error logging."""

# #     __tablename__ = "bbps_transactions_errors"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     client = Column(String(50), ForeignKey("bbps_clients.client_id"))
# #     biller_id = Column(String(50))
# #     error_message = Column(Text)
# #     error_code = Column(String(50))
# #     request_xml = Column(Text)
# #     response_xml = Column(Text)
# #     error_date = Column(DateTime, default=get_ist_time, nullable=False)

# #     # Indexes for error analysis
# #     __table_args__ = (
# #         Index("ix_err_client", "client"),
# #         Index("ix_err_biller", "biller_id"),
# #         Index("ix_err_code", "error_code"),
# #         Index("ix_err_date", "error_date"),
# #     )


# # class GenerateReferenceNo(Base):
# #     """Reference number generation tracking."""

# #     __tablename__ = "generated_reference_no"

# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     reference_no = Column(String(50), unique=True, nullable=False)
# #     generated_at = Column(DateTime, default=get_ist_time, nullable=False)

# #     # Index for uniqueness check
# #     __table_args__ = (Index("ix_ref_no", "reference_no"),)




"""
Optimized PostgreSQL models with proper indexing for fast queries.
Use these models for best performance with async PostgreSQL.
"""

from decimal import Decimal
import pytz
from datetime import datetime
from sqlalchemy import (
    TIMESTAMP,
    Boolean,
    Column,
    Integer,
    String,
    Text,
    func,
    ForeignKey,
    DateTime,
    Numeric,
    Index,
)
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base

# IST timezone
IST = pytz.timezone("Asia/Kolkata")


def get_ist_time():
    """Get current time in IST timezone (naive datetime for PostgreSQL compatibility)."""
    # Convert UTC to IST and remove timezone info for TIMESTAMP WITHOUT TIME ZONE
    ist_time = datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
    return ist_time.replace(tzinfo=None)  # Return naive datetime


class Biller(Base):
    """Biller master data with optimized indexes."""

    __tablename__ = "billers"

    blr_id = Column(String(50), primary_key=True)
    blr_name = Column(String(255), nullable=False)
    blr_alias_name = Column(String(255), nullable=False)
    blr_category_name = Column(String(255), nullable=False)
    blr_coverage = Column(String(255))
    blr_image = Column(Text, nullable=True)  # Biller image (base64 or URL)

    # Composite index for category + name queries
    __table_args__ = (
        Index("ix_biller_category_name", "blr_category_name", "blr_name"),
        Index("ix_biller_name_search", "blr_name"),  # For name searches
    )


class BillerMDM(Base):
    """Biller MDM with PostgreSQL optimizations."""

    __tablename__ = "biller_mdm"

    id = Column(Integer, primary_key=True, autoincrement=True)
    blr_id = Column(String(50), nullable=False)
    category = Column(String(255), nullable=False)
    mdm_xml = Column(Text)
    image_base64 = Column(Text)
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Composite index for biller + category lookups
    __table_args__ = (
        Index("ix_mdm_biller_id", "blr_id"),
        Index("ix_mdm_category", "category"),
        Index("ix_mdm_biller_category", "blr_id", "category"),  # Composite
    )


class BillerDetails(Base):
    """Detailed biller information parsed from MDM XML."""

    __tablename__ = "biller_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    blr_id = Column(String(50), nullable=False, unique=True)

    # Basic biller info
    biller_name = Column(String(255), nullable=True)
    biller_alias_name = Column(String(255), nullable=True)
    biller_category = Column(String(255), nullable=True)
    biller_description = Column(Text, nullable=True)

    # Biller configuration flags
    biller_adhoc = Column(String(10), nullable=True)  # true/false
    biller_coverage = Column(String(50), nullable=True)  # IND, etc.
    biller_fetch_requirement = Column(String(50), nullable=True)  # NOT_SUPPORTED, MANDATORY, etc.
    biller_payment_exactness = Column(String(100), nullable=True)
    biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, NOT_SUPPORTED
    support_pending_status = Column(String(10), nullable=True)  # Yes/No
    support_deemed = Column(String(10), nullable=True)  # Yes/No
    biller_status = Column(String(50), nullable=True)  # ACTIVE, INACTIVE
    biller_timeout = Column(Integer, nullable=True)  # timeout in seconds

    # Amount options
    biller_amount_options = Column(String(255), nullable=True)
    recharge_amount_in_validation_request = Column(String(255), nullable=True)

    # Plan related
    plan_mdm_requirement = Column(String(50), nullable=True)  # NOT_SUPPORTED, MANDATORY
    biller_response_type = Column(String(50), nullable=True)  # SINGLE, MULTIPLE

    # XML fields for complex structures
    biller_input_params_xml = Column(Text, nullable=True)
    biller_additional_info_xml = Column(Text, nullable=True)
    biller_payment_modes_xml = Column(Text, nullable=True)
    biller_payment_channels_xml = Column(Text, nullable=True)
    biller_additional_info_payment_xml = Column(Text, nullable=True)
    plan_additional_info_xml = Column(Text, nullable=True)
    biller_plan_response_params_xml = Column(Text, nullable=True)

    # Fee information
    interchange_fee_xml = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes
    __table_args__ = (
        Index("ix_biller_details_blr_id", "blr_id"),
        Index("ix_biller_details_category", "biller_category"),
        Index("ix_biller_details_status", "biller_status"),
    )


class Banks(Base):
    """Banks master with priority sorting."""

    __tablename__ = "banks_list"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bankName = Column(String(255), nullable=False)
    status = Column(Boolean, default=True, nullable=False)
    bankImage = Column(Text)
    priority = Column(Boolean, default=False, nullable=False)
    stored_date = Column(DateTime, default=get_ist_time)

    # Composite index for active banks with priority
    __table_args__ = (
        Index("ix_bank_name", "bankName"),
        Index("ix_bank_status_priority", "status", "priority", "bankName"),
    )


class BanksIFSCS(Base):
    """Bank IFSC codes with location indexes."""

    __tablename__ = "banks_ifscs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bankName = Column(String(255), nullable=False)
    branch = Column(String(255))
    ifsc = Column(String(255), unique=True, nullable=False)
    city1 = Column(String(255))
    city2 = Column(String(255))
    state = Column(String(255))
    stdcode = Column(String(255))
    phone = Column(String(255))
    address = Column(Text)
    stored_date = Column(DateTime, default=get_ist_time)

    # Optimized indexes for location-based queries
    __table_args__ = (
        Index("ix_ifsc_code", "ifsc"),  # Primary lookup
        Index("ix_ifsc_bank", "bankName"),
        Index("ix_ifsc_bank_city", "bankName", "city1"),  # Common query
        Index("ix_ifsc_bank_state", "bankName", "state"),
        Index("ix_ifsc_location", "state", "city1"),  # Location search
    )


class BillFetchedByUser(Base):
    """Bill fetch history with user tracking."""

    __tablename__ = "bill_fetched_by_user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fetched_by = Column(String(50), nullable=False)
    mobile_number = Column(String(50), nullable=False)
    reference_no = Column(String(50), nullable=False)
    blr_id = Column(String(50), nullable=False)
    category = Column(String(255))
    bill_response_xml = Column(Text)
    last_fetched_at = Column(DateTime, default=get_ist_time, nullable=False)

    # Composite indexes for user bill history queries
    __table_args__ = (
        Index("ix_bill_fetch_user", "fetched_by"),
        Index("ix_bill_fetch_mobile", "mobile_number"),
        Index("ix_bill_fetch_ref", "reference_no"),
        Index("ix_bill_fetch_user_date", "fetched_by", "last_fetched_at"),
        Index("ix_bill_fetch_biller_user", "blr_id", "fetched_by"),
    )


class Users(Base):
    """BBPS client users with KYC tracking."""

    __tablename__ = "bbps_clients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(String(50), unique=True, nullable=False)
    client_name = Column(String(255))
    client_company_name = Column(String(255))
    client_contact_no = Column(String(50))
    client_password = Column(Text)
    client_address = Column(Text)
    is_online__aadharkyc_enabled = Column(String(50))
    is_online__pan_kyc_enabled = Column(String(50))
    is_fingerprint_enabled = Column(Boolean, default=False)
    client_ip = Column(String(50))
    is_blocked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=get_ist_time, nullable=False)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes for client lookups and filtering
    __table_args__ = (
        Index("ix_client_id", "client_id"),
        Index("ix_client_name", "client_name"),
        Index("ix_client_contact", "client_contact_no"),
        Index("ix_client_active", "is_blocked", "created_at"),
    )


class ClientRecharges(Base):
    """Client wallet top-ups."""

    __tablename__ = "client_topups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topup_by = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    reference_number = Column(String(100))
    recharge_date = Column(DateTime, default=get_ist_time, nullable=False)
    created_at = Column(DateTime, default=get_ist_time)

    # Indexes for client recharge history
    __table_args__ = (
        Index("ix_topup_client", "topup_by"),
        Index("ix_topup_date", "recharge_date"),
        Index("ix_topup_client_date", "topup_by", "recharge_date"),
    )


class BBPSTransactions(Base):
    """BBPS payment transactions with full tracking."""

    __tablename__ = "bbps_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
    biller_id = Column(String(50), nullable=False)
    biller_name = Column(String(255))
    category = Column(String(255))
    mobile_number = Column(String(50))
    customer_name = Column(String(255))
    amount = Column(Numeric(18, 2), nullable=False)

    # Reference numbers
    sent_reference_no = Column(String(100))
    internal_reference_no = Column(String(100))
    approval_reference_no = Column(String(100))
    txn_reference_no = Column(String(100))

    # Status tracking
    status = Column(String(50), nullable=False)  # SUCCESS, FAILED, PENDING
    payment_mode = Column(String(50))

    # XML responses
    request_xml = Column(Text)
    response_xml = Column(Text)

    # Timestamps
    transaction_date = Column(DateTime, default=get_ist_time, nullable=False)
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Comprehensive indexes for transaction queries
    __table_args__ = (
        Index("ix_txn_client", "client"),
        Index("ix_txn_biller", "biller_id"),
        Index("ix_txn_status", "status"),
        Index("ix_txn_date", "transaction_date"),
        Index("ix_txn_client_date", "client", "transaction_date"),
        Index("ix_txn_client_status", "client", "status"),
        Index("ix_txn_sent_ref", "sent_reference_no"),
        Index("ix_txn_approval_ref", "approval_reference_no"),
        Index("ix_txn_txn_ref", "txn_reference_no"),
        Index("ix_txn_mobile", "mobile_number"),
        # Composite index for dashboard queries
        Index("ix_txn_dashboard", "client", "status", "transaction_date"),
    )


class TransactionsErrors(Base):
    """Failed transaction error logging."""

    __tablename__ = "bbps_transactions_errors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client = Column(String(50), ForeignKey("bbps_clients.client_id"))
    biller_id = Column(String(50))
    error_message = Column(Text)
    error_code = Column(String(50))
    request_xml = Column(Text)
    response_xml = Column(Text)
    error_date = Column(DateTime, default=get_ist_time, nullable=False)

    # Indexes for error analysis
    __table_args__ = (
        Index("ix_err_client", "client"),
        Index("ix_err_biller", "biller_id"),
        Index("ix_err_code", "error_code"),
        Index("ix_err_date", "error_date"),
    )


class GenerateReferenceNo(Base):
    """Reference number generation tracking."""

    __tablename__ = "generated_reference_no"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reference_no = Column(String(50), unique=True, nullable=False)
    generated_at = Column(DateTime, default=get_ist_time, nullable=False)

    # Index for uniqueness check
    __table_args__ = (Index("ix_ref_no", "reference_no"),)


# class BillerConfiguration(Base):
#     """
#     Biller configuration from BBPS MDM (Master Data Management).
#     Stores all biller info fields as per BBPS API Integration Document.
#     """

#     __tablename__ = "biller_configuration"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     biller_id = Column(String(14), unique=True, nullable=False, index=True)

#     # Basic biller info
#     biller_name = Column(String(255), nullable=True)
#     biller_category = Column(String(100), nullable=True)
#     biller_adhoc = Column(Boolean, nullable=True)  # true/false - accepts ad-hoc payments
#     biller_coverage = Column(String(50), nullable=True)  # IND, State/UT, City/District
#     biller_description = Column(Text, nullable=True)

#     # Fetch and validation requirements
#     biller_fetch_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED
#     biller_payment_exactness = Column(String(50), nullable=True)  # Exact, Exact and above, Exact and below
#     biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

#     # Support flags
#     support_pending_status = Column(Boolean, nullable=True)  # Yes/No
#     support_deemed = Column(Boolean, nullable=True)  # Yes/No

#     # Timeout and amount options
#     biller_timeout = Column(Integer, nullable=True)  # timeout in seconds
#     biller_amount_options = Column(String(255), nullable=True)

#     # Recharge and plan info
#     recharge_amount_in_validation_request = Column(String(50), nullable=True)
#     plan_mdm_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

#     # Additional info (stored as JSON/Text for flexibility)
#     biller_additional_info = Column(JSONB, nullable=True)
#     biller_additional_info_payment = Column(JSONB, nullable=True)
#     plan_additional_info = Column(JSONB, nullable=True)

#     # Timestamps
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes
#     __table_args__ = (
#         Index("ix_biller_config_category", "biller_category"),
#         Index("ix_biller_config_coverage", "biller_coverage"),
#         Index("ix_biller_config_fetch_req", "biller_fetch_requirement"),
#     )


class BillerConfiguration(Base):
    """
    Biller configuration from BBPS MDM (Master Data Management).
    Stores all biller info fields as per BBPS API Integration Document.
    """

    __tablename__ = "biller_configuration"

    id = Column(Integer, primary_key=True, autoincrement=True)
    biller_id = Column(String(14), unique=True, nullable=False, index=True)

    # Basic biller info
    biller_name = Column(String(255), nullable=True)
    biller_category = Column(String(100), nullable=True)
    biller_adhoc = Column(Boolean, nullable=True)  # true/false - accepts ad-hoc payments
    biller_coverage = Column(String(50), nullable=True)  # IND, State/UT, City/District
    biller_description = Column(Text, nullable=True)

    # Fetch and validation requirements
    biller_fetch_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED
    biller_payment_exactness = Column(String(50), nullable=True)  # Exact, Exact and above, Exact and below
    biller_support_bill_validation = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

    # Support flags
    support_pending_status = Column(Boolean, nullable=True)  # Yes/No
    support_deemed = Column(Boolean, nullable=True)  # Yes/No

    # Timeout and amount options
    biller_timeout = Column(Integer, nullable=True)  # timeout in seconds
    biller_amount_options = Column(String(255), nullable=True)

    # Recharge and plan info
    recharge_amount_in_validation_request = Column(String(50), nullable=True)
    plan_mdm_requirement = Column(String(50), nullable=True)  # MANDATORY, OPTIONAL, NOT_SUPPORTED

    # Additional info (stored as JSON/Text for flexibility)
    biller_additional_info = Column(JSONB, nullable=True)
    biller_additional_info_payment = Column(JSONB, nullable=True)
    plan_additional_info = Column(JSONB, nullable=True)

    # Store raw XML for complex nested structures
    biller_input_params_xml = Column(Text, nullable=True)
    biller_payment_channels_xml = Column(Text, nullable=True)
    biller_payment_modes_xml = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes
    __table_args__ = (
        Index("ix_biller_config_category", "biller_category"),
        Index("ix_biller_config_coverage", "biller_coverage"),
        Index("ix_biller_config_fetch_req", "biller_fetch_requirement"),
    )



class BillerInputParam(Base):
    """
    Biller input parameters from BBPS MDM.
    Stores the input parameters required for bill fetch/payment.
    """

    __tablename__ = "biller_input_params"

    id = Column(Integer, primary_key=True, autoincrement=True)
    biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

    # Parameter details
    param_name = Column(String(100), nullable=False)
    data_type = Column(String(50), nullable=True)  # ALPHANUMERIC, NUMERIC, etc.
    is_optional = Column(Boolean, nullable=True)
    min_length = Column(Integer, nullable=True)
    max_length = Column(Integer, nullable=True)
    regex = Column(String(500), nullable=True)
    visibility = Column(String(50), nullable=True)  # Visible, Hidden
    param_values = Column(JSONB, nullable=True)  # List of allowed values

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes
    __table_args__ = (
        Index("ix_input_param_biller_id", "biller_id"),
        Index("ix_input_param_name", "param_name"),
    )


class BillerPaymentChannel(Base):
    """
    Biller payment channels from BBPS MDM.
    Stores supported payment channels with min/max amounts.
    """

    __tablename__ = "biller_payment_channels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

    # Payment channel details
    payment_channel_name = Column(String(100), nullable=False)  # INT, BNKBRNCH, AGT, ATM, etc.
    min_amount = Column(Numeric(18, 2), nullable=True)
    max_amount = Column(Numeric(18, 2), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes
    __table_args__ = (
        Index("ix_payment_channel_biller_id", "biller_id"),
        Index("ix_payment_channel_name", "payment_channel_name"),
    )


class BillerPaymentMode(Base):
    """
    Biller payment modes from BBPS MDM.
    Stores supported payment modes (Internet Banking, Debit Card, etc.).
    """

    __tablename__ = "biller_payment_modes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    biller_id = Column(String(14), ForeignKey("biller_configuration.biller_id", ondelete="CASCADE"), nullable=False)

    # Payment mode details
    payment_mode = Column(String(100), nullable=False)  # Internet Banking, Debit Card, etc.
    min_amount = Column(Numeric(18, 2), nullable=True)
    max_amount = Column(Numeric(18, 2), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes
    __table_args__ = (
        Index("ix_payment_mode_biller_id", "biller_id"),
        Index("ix_payment_mode_name", "payment_mode"),
    )


class BillFetchHistory(Base):
    """
    Bill fetch history for tracking and auditing.
    Stores all bill fetch requests with user, app provider, and input params.
    """

    __tablename__ = "bill_fetch_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # App and user tracking
    app_provider = Column(String(50), nullable=False)  # LCR, ODH, etc. (company name)
    fetched_by_user = Column(String(100), nullable=False)  # User ID who initiated fetch
    reference_no = Column(String(100), nullable=False)  # User-supplied reference number
    bbps_request_id = Column(String(100), nullable=True)  # BBPS-generated request ID (must be used in bill payment)


    # Biller info
    biller_id = Column(String(50), nullable=False)
    biller_name = Column(String(255), nullable=True)
    biller_category = Column(String(100), nullable=True)

    # Customer info
    customer_mobile = Column(String(20), nullable=True)

    # Input parameters stored as JSON
    input_params_json = Column(JSONB, nullable=True)

    # Request/Response tracking
    request_xml = Column(Text, nullable=True)
    response_xml = Column(Text, nullable=True)

    # Bill response data
    response_code = Column(String(10), nullable=True)
    response_reason = Column(String(255), nullable=True)
    bill_amount = Column(Numeric(18, 2), nullable=True)
    bill_date = Column(String(50), nullable=True)
    bill_number = Column(String(100), nullable=True)
    bill_period = Column(String(100), nullable=True)
    customer_name = Column(String(255), nullable=True)
    due_date = Column(String(50), nullable=True)

    # Additional response info stored as JSON
    additional_info_json = Column(JSONB, nullable=True)
    additional_info_xml = Column(Text, nullable=True) 
    amount_options_json = Column(JSONB, nullable=True)

    # Status
    status = Column(String(20), nullable=False, default="PENDING")  # PENDING, SUCCESS, FAILED
    error_message = Column(Text, nullable=True)

    # Timestamps
    fetched_at = Column(DateTime, default=get_ist_time, nullable=False)
    created_at = Column(DateTime, default=get_ist_time)

    # Indexes for efficient querying
    __table_args__ = (
        Index("ix_bill_fetch_app_provider", "app_provider"),
        Index("ix_bill_fetch_user", "fetched_by_user"),
        Index("ix_bill_fetch_ref", "reference_no"),
        Index("ix_bill_fetch_biller", "biller_id"),
        Index("ix_bill_fetch_status", "status"),
        Index("ix_bill_fetch_date", "fetched_at"),
        Index("ix_bill_fetch_app_user", "app_provider", "fetched_by_user"),
        Index("ix_bill_fetch_app_date", "app_provider", "fetched_at"),
    )


class PaidBillHistory(Base):
    """
    Paid bill history for tracking successful bill payments.
    Stores payment details with due dates for alerting users about upcoming bills.
    """

    __tablename__ = "paid_bill_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # App and user tracking
    app_provider = Column(String(50), nullable=False)  # LCR, ODH, etc. (company name)
    paid_by_user = Column(String(100), nullable=False)  # User ID who made the payment

    # Biller info
    biller_id = Column(String(50), nullable=False)
    biller_name = Column(String(255), nullable=True)
    biller_category = Column(String(100), nullable=True)

    # Customer info
    customer_mobile = Column(String(20), nullable=True)
    customer_name = Column(String(255), nullable=True)
    customer_email = Column(String(255), nullable=True)

    # Input parameters stored as JSON (for re-fetching bills)
    input_params_json = Column(JSONB, nullable=True)

    # Bill details
    bill_amount = Column(Numeric(18, 2), nullable=False)  # Amount paid in rupees
    bill_number = Column(String(100), nullable=True)
    bill_period = Column(String(100), nullable=True)
    bill_date = Column(String(50), nullable=True)

    # Due date tracking for alerts
    due_date = Column(String(50), nullable=True)  # Original due date from bill
    next_due_date = Column(DateTime, nullable=True)  # Calculated next due date for alerts
    billing_cycle_days = Column(Integer, nullable=True)  # Billing cycle in days (30, 60, etc.)

    # Payment details
    payment_mode = Column(String(50), nullable=True)  # Cash, UPI, NetBanking, etc.
    payment_date = Column(DateTime, default=get_ist_time, nullable=False)

    # Transaction reference numbers
    txn_reference_no = Column(String(100), nullable=True)  # BBPS transaction ref
    approval_ref_no = Column(String(100), nullable=True)  # Approval reference
    sent_reference_no = Column(String(100), nullable=True)  # Our reference

    # Status
    status = Column(String(20), nullable=False, default="SUCCESS")  # SUCCESS, REFUNDED

    # Alert settings
    alert_days_before = Column(Integer, nullable=True, default=5)  # Days before due to alert
    alert_enabled = Column(Boolean, default=True)  # Whether to send alerts for this bill
    last_alert_sent = Column(DateTime, nullable=True)  # Last time an alert was sent

    # Additional info
    additional_info_json = Column(JSONB, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=get_ist_time)
    updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

    # Indexes for efficient querying
    __table_args__ = (
        Index("ix_paid_bill_app_provider", "app_provider"),
        Index("ix_paid_bill_user", "paid_by_user"),
        Index("ix_paid_bill_biller", "biller_id"),
        Index("ix_paid_bill_category", "biller_category"),
        Index("ix_paid_bill_mobile", "customer_mobile"),
        Index("ix_paid_bill_payment_date", "payment_date"),
        Index("ix_paid_bill_next_due", "next_due_date"),
        Index("ix_paid_bill_alert", "alert_enabled", "next_due_date"),
        Index("ix_paid_bill_app_user", "app_provider", "paid_by_user"),
        Index("ix_paid_bill_app_biller", "app_provider", "biller_id"),
        Index("ix_paid_bill_txn_ref", "txn_reference_no"),
        # Composite index for due date alerts query
        Index("ix_paid_bill_due_alert", "app_provider", "alert_enabled", "next_due_date"),
    )































# """
# Optimized PostgreSQL models with proper indexing for fast queries.
# Use these models for best performance with async PostgreSQL.
# """

# from decimal import Decimal
# import pytz
# from datetime import datetime
# from sqlalchemy import (
#     TIMESTAMP,
#     Boolean,
#     Column,
#     Integer,
#     String,
#     Text,
#     func,
#     ForeignKey,
#     DateTime,
#     Numeric,
#     Index,
# )
# from sqlalchemy.dialects.postgresql import JSONB
# from app.core.database import Base

# # IST timezone
# IST = pytz.timezone("Asia/Kolkata")


# # def get_ist_time():
# #     """Get current time in IST timezone."""
# #     return datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
# def get_ist_time():
#     """Get current time in IST timezone (naive datetime for PostgreSQL compatibility)."""
#     # Convert UTC to IST and remove timezone info for TIMESTAMP WITHOUT TIME ZONE
#     ist_time = datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)
#     return ist_time.replace(tzinfo=None)  # Return naive datetime

# class Biller(Base):
#     """Biller master data with optimized indexes."""

#     __tablename__ = "billers"

#     blr_id = Column(String(50), primary_key=True)
#     blr_name = Column(String(255), nullable=False)
#     blr_alias_name = Column(String(255), nullable=False)
#     blr_category_name = Column(String(255), nullable=False)
#     blr_coverage = Column(String(255))

#     # Composite index for category + name queries
#     __table_args__ = (
#         Index("ix_biller_category_name", "blr_category_name", "blr_name"),
#         Index("ix_biller_name_search", "blr_name"),  # For name searches
#     )


# class BillerMDM(Base):
#     """Biller MDM with PostgreSQL optimizations."""

#     __tablename__ = "biller_mdm"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     blr_id = Column(String(50), nullable=False)
#     category = Column(String(255), nullable=False)
#     mdm_xml = Column(Text)
#     image_base64 = Column(Text)
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Composite index for biller + category lookups
#     __table_args__ = (
#         Index("ix_mdm_biller_id", "blr_id"),
#         Index("ix_mdm_category", "category"),
#         Index("ix_mdm_biller_category", "blr_id", "category"),  # Composite
#     )


# class Banks(Base):
#     """Banks master with priority sorting."""

#     __tablename__ = "banks_list"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255), nullable=False)
#     status = Column(Boolean, default=True, nullable=False)
#     bankImage = Column(Text)
#     priority = Column(Boolean, default=False, nullable=False)
#     stored_date = Column(DateTime, default=get_ist_time)

#     # Composite index for active banks with priority
#     __table_args__ = (
#         Index("ix_bank_name", "bankName"),
#         Index("ix_bank_status_priority", "status", "priority", "bankName"),
#     )


# class BanksIFSCS(Base):
#     """Bank IFSC codes with location indexes."""

#     __tablename__ = "banks_ifscs"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255), nullable=False)
#     branch = Column(String(255))
#     ifsc = Column(String(255), unique=True, nullable=False)
#     city1 = Column(String(255))
#     city2 = Column(String(255))
#     state = Column(String(255))
#     stdcode = Column(String(255))
#     phone = Column(String(255))
#     address = Column(Text)
#     stored_date = Column(DateTime, default=get_ist_time)

#     # Optimized indexes for location-based queries
#     __table_args__ = (
#         Index("ix_ifsc_code", "ifsc"),  # Primary lookup
#         Index("ix_ifsc_bank", "bankName"),
#         Index("ix_ifsc_bank_city", "bankName", "city1"),  # Common query
#         Index("ix_ifsc_bank_state", "bankName", "state"),
#         Index("ix_ifsc_location", "state", "city1"),  # Location search
#     )


# class BillFetchedByUser(Base):
#     """Bill fetch history with user tracking."""

#     __tablename__ = "bill_fetched_by_user"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     fetched_by = Column(String(50), nullable=False)
#     mobile_number = Column(String(50), nullable=False)
#     reference_no = Column(String(50), nullable=False)
#     blr_id = Column(String(50), nullable=False)
#     category = Column(String(255))
#     bill_response_xml = Column(Text)
#     last_fetched_at = Column(DateTime, default=get_ist_time, nullable=False)

#     # Composite indexes for user bill history queries
#     __table_args__ = (
#         Index("ix_bill_fetch_user", "fetched_by"),
#         Index("ix_bill_fetch_mobile", "mobile_number"),
#         Index("ix_bill_fetch_ref", "reference_no"),
#         Index("ix_bill_fetch_user_date", "fetched_by", "last_fetched_at"),
#         Index("ix_bill_fetch_biller_user", "blr_id", "fetched_by"),
#     )


# class Users(Base):
#     """BBPS client users with KYC tracking."""

#     __tablename__ = "bbps_clients"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client_id = Column(String(50), unique=True, nullable=False)
#     client_name = Column(String(255))
#     client_company_name = Column(String(255))
#     client_contact_no = Column(String(50))
#     client_password = Column(Text)
#     client_address = Column(Text)
#     is_online__aadharkyc_enabled = Column(String(50))
#     is_online__pan_kyc_enabled = Column(String(50))
#     is_fingerprint_enabled = Column(Boolean, default=False)
#     client_ip = Column(String(50))
#     is_blocked = Column(Boolean, default=False, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time, nullable=False)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Indexes for client lookups and filtering
#     __table_args__ = (
#         Index("ix_client_id", "client_id"),
#         Index("ix_client_name", "client_name"),
#         Index("ix_client_contact", "client_contact_no"),
#         Index("ix_client_active", "is_blocked", "created_at"),
#     )


# class ClientRecharges(Base):
#     """Client wallet top-ups."""

#     __tablename__ = "client_topups"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     topup_by = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     amount = Column(Numeric(18, 2), nullable=False)
#     reference_number = Column(String(100))
#     recharge_date = Column(DateTime, default=get_ist_time, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time)

#     # Indexes for client recharge history
#     __table_args__ = (
#         Index("ix_topup_client", "topup_by"),
#         Index("ix_topup_date", "recharge_date"),
#         Index("ix_topup_client_date", "topup_by", "recharge_date"),
#     )


# class BBPSTransactions(Base):
#     """BBPS payment transactions with full tracking."""

#     __tablename__ = "bbps_transactions"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     biller_id = Column(String(50), nullable=False)
#     biller_name = Column(String(255))
#     category = Column(String(255))
#     mobile_number = Column(String(50))
#     customer_name = Column(String(255))
#     amount = Column(Numeric(18, 2), nullable=False)

#     # Reference numbers
#     sent_reference_no = Column(String(100))
#     internal_reference_no = Column(String(100))
#     approval_reference_no = Column(String(100))
#     txn_reference_no = Column(String(100))

#     # Status tracking
#     status = Column(String(50), nullable=False)  # SUCCESS, FAILED, PENDING
#     payment_mode = Column(String(50))

#     # XML responses
#     request_xml = Column(Text)
#     response_xml = Column(Text)

#     # Timestamps
#     transaction_date = Column(DateTime, default=get_ist_time, nullable=False)
#     created_at = Column(DateTime, default=get_ist_time)
#     updated_at = Column(DateTime, default=get_ist_time, onupdate=get_ist_time)

#     # Comprehensive indexes for transaction queries
#     __table_args__ = (
#         Index("ix_txn_client", "client"),
#         Index("ix_txn_biller", "biller_id"),
#         Index("ix_txn_status", "status"),
#         Index("ix_txn_date", "transaction_date"),
#         Index("ix_txn_client_date", "client", "transaction_date"),
#         Index("ix_txn_client_status", "client", "status"),
#         Index("ix_txn_sent_ref", "sent_reference_no"),
#         Index("ix_txn_approval_ref", "approval_reference_no"),
#         Index("ix_txn_txn_ref", "txn_reference_no"),
#         Index("ix_txn_mobile", "mobile_number"),
#         # Composite index for dashboard queries
#         Index("ix_txn_dashboard", "client", "status", "transaction_date"),
#     )


# class TransactionsErrors(Base):
#     """Failed transaction error logging."""

#     __tablename__ = "bbps_transactions_errors"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"))
#     biller_id = Column(String(50))
#     error_message = Column(Text)
#     error_code = Column(String(50))
#     request_xml = Column(Text)
#     response_xml = Column(Text)
#     error_date = Column(DateTime, default=get_ist_time, nullable=False)

#     # Indexes for error analysis
#     __table_args__ = (
#         Index("ix_err_client", "client"),
#         Index("ix_err_biller", "biller_id"),
#         Index("ix_err_code", "error_code"),
#         Index("ix_err_date", "error_date"),
#     )


# class GenerateReferenceNo(Base):
#     """Reference number generation tracking."""

#     __tablename__ = "generated_reference_no"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     reference_no = Column(String(50), unique=True, nullable=False)
#     generated_at = Column(DateTime, default=get_ist_time, nullable=False)

#     # Index for uniqueness check
#     __table_args__ = (Index("ix_ref_no", "reference_no"),)
