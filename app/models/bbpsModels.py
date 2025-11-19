# from sqlalchemy import TIMESTAMP, Boolean, Column, Integer, String, Text, func
# from app.database.database import Base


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


# class fillFetchedByUser(Base):
#     __tablename__ = "bill_fetched_by_user"
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     fetched_by=Column(String(50), index=True)
#     mobile_number=Column(String(50), index=True)
#     reference_no=Column(String(50), index=True)

#     blr_id = Column(String(50), index=True)
#     category = Column(String(255), index=True)
#     bill_response_xml = Column(Text)