from typing import Optional
from pydantic import BaseModel


class PostBase(BaseModel):
    # __tablename__ = "posts"
    title:str
    content:str
    published:bool =True


class CreatePosts(PostBase):
    
    pass

class Post(PostBase):
    # pass
    title:str
    content:str
    published:bool



class BillerCategory(BaseModel):
     category:str
     
     
     
class FetchBill(BaseModel):
    billerid:str
    urldata:str
    mobile:str
    
class GetBillerInfoInput(BaseModel):
    billerid:str
    # urldata:str
    # mobile:str
    
    
class PayBill(BaseModel):
    billerid:str
    urldata:str
    mobile:str
    referenceno:str
    amount:float
    fetchBillId:int


class TransactionStatusRequest(BaseModel):
    """Request schema for transaction status API."""
    tracking_ref_id: str
    tracking_type: str = "BY_TRACKING_REF_ID"  # BY_TRACKING_REF_ID or BY_TXN_REF_ID


class ComplaintRegistrationRequest(BaseModel):
    """Request schema for complaint registration API."""
    txn_ref_id: str
    complaint_type: str  # TRANSACTION, SERVICE
    complaint_desc: str
    participant_type: str  # AGENT, COU
    participant_id: str
    complaint_disposition: Optional[str] = None
    service_reason: Optional[str] = None


class ComplaintTrackingRequest(BaseModel):
    """Request schema for complaint tracking API."""
    complaint_id: str


class BillerValidationRequest(BaseModel):
    """Request schema for biller validation API."""
    agent_id: str
    agent_device_info: dict
    customer_info: dict
    biller_id: str
    input_params: dict


class PlanDetailsRequest(BaseModel):
    """Request schema for plan pull API."""
    biller_id: str
    plan_type: Optional[str] = None


class DepositEnquiryRequest(BaseModel):
    """Request schema for deposit enquiry API."""
    from_date: str  # YYYY-MM-DD format
    to_date: str  # YYYY-MM-DD format