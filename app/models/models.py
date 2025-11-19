# from decimal import Decimal
# import pytz

# from datetime import datetime  # Correct import
# from sqlalchemy import TIMESTAMP, Boolean, Column, Integer, String, Text, func,ForeignKey,DateTime,Numeric
# from app.core.database import Base

# # Define IST timezone
# IST = pytz.timezone("Asia/Kolkata")

# # Function to get IST time
# def get_ist_time():
#     return datetime.utcnow().replace(tzinfo=pytz.utc).astimezone(IST)

# class Post(Base):
#     __tablename__ = "posts"
#     id=Column(Integer,primary_key=True,index=True,nullable=False)
#     title=Column(String,nullable=False)
#     content=Column(String,nullable=False)
#     # published=Column(Boolean,server_default='TRUE')
#     # published = Column(Boolean, server_default='1')  # Store 1 for True, 0 for False
#     published = Column(Boolean, default=True)

#     # created_at=Column(TIMESTAMP(timezone=True),server_
#     # default=func.now(),)	
    
    
# class Biller(Base):
#     __tablename__ = "billers"
#     blr_id = Column(String(50), primary_key=True, index=True)
#     blr_name = Column(String(255), index=True)
#     blr_category_name = Column(String(255))
#     blr_coverage = Column(String(255))
    
    
# class BillerMDM(Base):
#     __tablename__ = "biller_mdm"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     blr_id = Column(String(50), index=True)
#     category = Column(String(255), index=True)
#     mdm_xml = Column(Text)
#     image_base64 = Column(Text, nullable=True)  # Uses NVARCHAR(MAX)


# class Banks(Base):
#     __tablename__ = "banks_list"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255), index=True)
#     # bankImage = Column(String(255), index=True)
#     status = Column(Boolean, default=True)
#     bankImage = Column(Text, nullable=True)  # Uses NVARCHAR(MAX)
#     priority=Column(Boolean, default=False)
#     stored_date = Column(DateTime, default=get_ist_time, index=True)
    
    
# # class BanksCopied(Base):
# #     __tablename__ = "allbanklist"
# #     Id = Column(Integer, primary_key=True, autoincrement=True)
# #     bankname = Column(String(255), index=True)
# #     # bankImage = Column(String(255), index=True)
# #     status = Column(Boolean, default=True)
# #     banklogo = Column(Text, nullable=True)  # Uses NVARCHAR(MAX)
# #     create_date = Column(DateTime, default=get_ist_time, index=True)
    

# class BanksIFSCS(Base):
#     __tablename__ = "banks_ifscs"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     bankName = Column(String(255))
#     branch = Column(String(255))
#     ifsc = Column(String(255), index=True)
#     city1 = Column(String(255),nullable=True,index=True)
#     city2 = Column(String(255),nullable=True,index=True)
#     state = Column(String(255),nullable=True,index=True)
#     stdcode = Column(String(255),nullable=True)
#     phone = Column(String(255),nullable=True)
    
#     # # bankImage = Column(String(255), index=True)
#     # status = Column(Boolean, default=True)
#     address = Column(Text, nullable=True)  # Uses NVARCHAR(MAX)
#     stored_date=Column(DateTime, default=get_ist_time, index=True)





# # class BanksIFSCSCopied(Base):
# #     __tablename__ = "Bank_ifsc"
# #     # id = Column(Integer, primary_key=True, autoincrement=True)
# #     BANK = Column(String(255))
    
# #     BRANCH = Column(String(255))
# #     # IFSC = Column(String(255), index=True)
# #     IFSC = Column(String(255), primary_key=True, index=True)  # Make IFSC the primary key

# #     CITY1 = Column(String(255),nullable=True,index=True)
# #     CITY2 = Column(String(255),nullable=True,index=True)
# #     STATE = Column(String(255),nullable=True,index=True)
# #     # STDCODE = Column(String(255),nullable=True)
# #     STDCODE = Column(String(255), name="STD CODE", nullable=True)  # Maps "STD CODE" column in DB to STDCODE in Python

# #     PHONE = Column(String(255),nullable=True)
    
# #     # # bankImage = Column(String(255), index=True)
# #     # status = Column(Boolean, default=True)
# #     ADDRESS = Column(Text, nullable=True)  # Uses NVARCHAR(MAX)
# #     # stored_date=Column(DateTime, default=get_ist_time, index=True)

# class BillFetchedByUser(Base):
#     __tablename__ = "bill_fetched_by_user"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     fetched_by=Column(String(50), index=True)
#     mobile_number=Column(String(50), index=True)
#     reference_no=Column(String(50), index=True)

#     blr_id = Column(String(50), index=True)
#     category = Column(String(255), index=True)
#     bill_response_xml = Column(Text)
#     # bill_fetch_date=
#     last_fetched_at = Column(DateTime, default=get_ist_time, index=True)
    
    
 
 
 
# class Users(Base):
    
#     __tablename__ = "bbps_clients"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client_id=Column(String(50),unique=True,index=True)
#     client_name=Column(String(255), index=True,nullable=True)
#     client_company_name=Column(String(255), index=True,nullable=True)
#     client_contact_no=Column(String(50), index=True,nullable=True)
#     client_password=Column(Text, nullable=True)
#     client_address=Column(Text, nullable=True)
#     is_online__aadharkyc_enabled=Column(String(50), index=False)
#     is_online__pan_kyc_enabled=Column(String(50), index=False)
#     is_fingerprint_enabled=Column(Boolean, default=False)
#     client_ip=Column(String(50),nullable=True)
#     is_blocked=Column(Boolean, default=False)
#     created_at=Column(DateTime, default=get_ist_time, index=True)
    

# # class ClientRecharges(Base):
# #     __tablename__ = "client_topups"
# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     topup_by = Column(String(50), ForeignKey("users.client_id"), nullable=False)

# #     amount=Column(String(50), index=True)
# #     recharge_date=Column(String(50), index=True)
# #     recharge_status=Column(Boolean, default=False)
# #     # recharge_reference_no=Column(String(50), index=True)
# #     recharge_reference_no: datetime = Column(default_factory=datetime.utcnow)
   
    




# class ClientRecharges(Base):
#     __tablename__ = "client_topups"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     topup_by = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     amount = Column(Numeric(18, 2), index=True, nullable=False)
    
#     # Store recharge_date in IST
#     recharge_date = Column(DateTime, default=get_ist_time, index=True)
#     recharge_status = Column(Boolean, default=False)

#     # Store recharge_reference_no in IST
#     recharge_reference_no = Column(String(50), index=True,unique=True)
    
    
   
   
# class BBPSTransactions(Base):
#     __tablename__ = "bbps_transactions"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False)
#     user_mobileno = Column(String(50),  nullable=False)
#     user_fullname = Column(String(50),  nullable=False)
#     amount = Column(Numeric(18, 2), index=True, nullable=False)
    
#     # Store recharge_date in IST
#     transaction_date = Column(DateTime, default=get_ist_time, index=True)
#     transaction_status = Column(Boolean, default=False)

#     # Store recharge_reference_no in IST
#     transaction_reference_no =  Column(String(50), index=True,unique=True)
#     approvalRefNumber=Column(String(50), index=True,unique=True)
#     sent_reference_no=Column(String(50), index=True,unique=True)
#     internal_reference_no=Column(String(50), index=True,unique=True)
#     transaction_xml_response = Column(Text)
     
    
# class TransactionsErrors(Base):
#     __tablename__ = "bbps_transactions_errors"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     client = Column(String(50), ForeignKey("bbps_clients.client_id"), nullable=False, index=True)
#     user_mobileno = Column(String(50),  nullable=False, index=True)
#     user_fullname = Column(String(50),  nullable=False, index=True,)
#     amount = Column(Numeric(18, 2), index=True, nullable=False)
    
#     # Store recharge_date in IST
#     transaction_date = Column(DateTime, default=get_ist_time, index=True)
#     transaction_status = Column(Boolean, default=False)

#     # Store recharge_reference_no in IST
#     approvalRefNumber=Column(String(50), index=True,unique=True)
#     transaction_reference_no = Column(String(50), index=True,unique=True)
#     sent_reference_no=Column(String(50), index=True,unique=True)
#     transaction_sent_xml_response = Column(Text)
#     transaction_received_xml_response = Column(Text)





# # class BillBillPayments(Base):
# #     __tablename__ = "bill_fetched_by_user"
# #     id = Column(Integer, primary_key=True, autoincrement=True)
# #     fetched_by=Column(String(50), index=True)
# #     mobile_number=Column(String(50), index=True)
# #     reference_no=Column(String(50), index=True)

# #     blr_id = Column(String(50), index=True)
# #     category = Column(String(255), index=True)
# #     bill_response_xml = Column(Text)
# #     # bill_fetch_date=
# #     last_fetched_at = Column(DateTime, default=get_ist_time, index=True)
    
    
    
    
    
# class GenerateReferenceNo(Base):
#     __tablename__ = "generated_refernce_no"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     reference_no=Column(String(50), index=True)