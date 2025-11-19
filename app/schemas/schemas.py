from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True


class CreatePosts(PostBase):
    pass


class Post(PostBase):
    title: str
    content: str
    published: bool


class BillerCategory(BaseModel):
    category: str


class FetchBill(BaseModel):
    billerid: str
    urldata: str
    mobile: str


class BankBranchIn(BaseModel):
    """Schema for querying bank branches by bank name."""
    bankName: str


class GetBillerInfoInput(BaseModel):
    billerid: str


class PayBill(BaseModel):
    billerid: str
    urldata: str
    mobile: str
    referenceno: str
    amount: float
    fetchBillId: int
    client_id: Optional[str] = None
    user_mobile: Optional[str] = None
    user_fullname: Optional[str] = None


# Bank Schema
class BankBase(BaseModel):
    bankName: str
    status: bool = True
    priority: bool = False
    bankImage: Optional[str] = None


class BankCreate(BankBase):
    pass


class Bank(BankBase):
    id: int
    stored_date: datetime

    model_config = ConfigDict(from_attributes=True)


# BanksIFSCS Schema
class BanksIFSCSBase(BaseModel):
    bankName: str
    branch: str
    ifsc: str
    city1: Optional[str] = None
    city2: Optional[str] = None
    state: Optional[str] = None
    stdcode: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class BanksIFSCSCreate(BanksIFSCSBase):
    pass


class BanksIFSCS(BanksIFSCSBase):
    id: int
    stored_date: datetime

    model_config = ConfigDict(from_attributes=True)