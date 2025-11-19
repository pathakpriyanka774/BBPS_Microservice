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
    
class BankBranchIn(BaseModel):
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