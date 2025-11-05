# import asyncio
import datetime
import os
from fastapi import Depends, FastAPI, HTTPException, Response,status
# import time
# from pydantic import BaseModel
from fastapi.params import Body
import requests
from . import models,schemas
from .database import engine,SessionLocal,get_db
from sqlalchemy.orm import Session
import pandas as pd
from .utils import CCAvenueEncryptDecrypt,parse_xml,generate_request_id,get_julian_date
# models.Base.metadata.create_all(bind=engine)
import xml.etree.ElementTree as ET

from dotenv import load_dotenv
load_dotenv()


# crate dependency
def get_db():
    # db=models.SessionLocal()
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Creates a new database session (db = models.SessionLocal()).
# Yields (yield db) the session to the function calling it.
# Once the request is complete, the session is closed (db.close()).


app =FastAPI()




@app.post("/upload-billers/")
def upload_billers(db: Session = Depends(get_db)):
    """Insert biller data from an Excel file into the database."""
    try:
        file_path = r"C:\Users\Administrator\Downloads\BBPSAPI\BBPSAPI\bbps339.xlsx"
        df = pd.read_excel(file_path)
        
        for _, row in df.iterrows():
            biller = models.Biller(
                blr_id=row["blr_id"],
                blr_name=row["blr_name"],
                blr_category_name=row["blr_category_name"],
                blr_coverage=row["blr_coverage"]
            )
            db.merge(biller)  # Merge to avoid duplicates
        
        db.commit()
        return {"message": "Biller data inserted successfully."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/billers/")
def get_billers(db: Session = Depends(get_db)):
    """Retrieve all billers from the database."""
    return db.query(models.Biller).all()


@app.get("/billers/by-category/")
def get_billers_by_category(category: str, db: Session = Depends(get_db)):
    """Retrieve billers by category from the database."""
    billers = db.query(models.Biller).filter(models.Biller.blr_category_name == category).all()
    if not billers:
        raise HTTPException(status_code=404, detail="No billers found for this category")
    return billers


@app.get("/billers/categories/")
def get_distinct_categories(db: Session = Depends(get_db)):
    """Retrieve distinct biller categories from the database."""
    categories = db.query(models.Biller.blr_category_name).distinct().all()
    return [category[0] for category in categories]



def send_bbps_request(xml_request):
    """ Encrypt and send request to BBPS API with HEX-encoded encryption """
    
    
    nwreq=CCAvenueEncryptDecrypt()
    encrypted_request=nwreq.encrypt(xml_request)
   
    request_id=generate_request_id()
  
   
    BBPS_API_URL = os.getenv("BBPS_API_BASE_URL")
    ACCESS_CODE = os.getenv("ACCESS_CODE")

    INSTITUTE_ID = os.getenv("INSTITUTE_ID")
    VERSION = os.getenv("VERSION")
    
    url = f"{BBPS_API_URL}accessCode={ACCESS_CODE}&requestId={request_id}&ver={VERSION}&instituteId={INSTITUTE_ID}"
    headers = {"Content-Type": "application/xml"}

    # headers = {"Content-Type": "application/x-www-form-urlencoded"}
    
    # response = requests.post(BBPS_API_URL, data=payload, headers=headers)
    response = requests.post(url, data=encrypted_request, headers=headers, verify=False)

    if response.status_code == 200:
        print('Response text:', response.text)
        # decrypted_response = EncryptionBBPS.decrypt_response(response.text)
        decrypted_response=nwreq.decrypt(response.text)
        if decrypted_response:
            #  if decrypted_response:
            file_name = f"bbps_response_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.xml"
            with open(file_name, "w", encoding="utf-8") as file:
                file.write(decrypted_response)
            print(f"Response saved in {file_name}")
            return decrypted_response
        
        else:
            return False
        
        
    return False





@app.get("/billers/categories/")
def get_distinct_categories(db: Session = Depends(get_db)):
    """Retrieve distinct biller categories from the database."""
    categories = db.query(models.Biller.blr_category_name).distinct().all()
    return [category[0] for category in categories]

# @app.post("/update-mdm/")
# def update_mdm_by_category(category: str, db: Session = Depends(get_db)):
#     """Update MDM category-wise by sending requests to BBPS API."""
#     billers = db.query(models.Biller).filter(models.Biller.blr_category_name == category).all()
#     if not billers:
#         raise HTTPException(status_code=404, detail="No billers found for this category")
    
#     xml_request = """<?xml version="1.0" encoding="UTF-8"?><billerInfoRequest>"""
#     for biller in billers:
#         xml_request += f"<billerId>{biller.blr_id}</billerId>"
#     xml_request += "</billerInfoRequest>"
    
#     response = send_bbps_request(xml_request)
    
#     if response:
#         ...
        
#     return {"message": "MDM update request sent", "response": response}




def update_large_mdms():
    xml_request = """<?xml version="1.0" encoding="UTF-8"?><billerInfoRequest>"""
    for biller in billers:
        xml_request += f"<billerId>{biller.blr_id}</billerId>"
    xml_request += "</billerInfoRequest>"
    
    response = send_bbps_request(xml_request)
    
    

    if response:
        try:
            root = ET.fromstring(response)
            response_code = root.find("responseCode").text
            if response_code != "000":
                raise HTTPException(status_code=400, detail="Invalid response from API")
            
            billers_data = root.findall("biller")
            for biller_element in billers_data:
                blr_id = biller_element.find("billerId").text
                category = biller_element.find("billerCategory").text
                mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')
                
                mdm_entry = db.query(models.BillerMDM).filter(models.BillerMDM.blr_id == blr_id).first()
                if mdm_entry:
                    mdm_entry.mdm_xml = mdm_xml
                else:
                    mdm_entry = models.BillerMDM(
                        blr_id=blr_id,
                        category=category,
                        mdm_xml=mdm_xml
                    )
                    db.add(mdm_entry)
            
            db.commit()
            return {"message": "MDM data updated successfully for multiple billers"}
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    else:
        raise HTTPException(status_code=500, detail="Failed to fetch response from BBPS API")



@app.get("/update-mdm/")
def update_mdm_by_category(category:str, db: Session = Depends(get_db)):
    
    """Update MDM category-wise by sending requests to BBPS API."""
    # print(billerCategory)
    
    if category:
        if category == 'Education Fees':
            # process the records 100 billers at a time
            update_large_mdms()
            # billers = db.query(models.Biller).filter(models.Biller.blr_category_name == category).all()

        
        else:
            billers = db.query(models.Biller).filter(models.Biller.blr_category_name == category).all()
    if not billers:
        raise HTTPException(status_code=404, detail="No billers found for this category")
    
    # return {"message": billers}

    xml_request = """<?xml version="1.0" encoding="UTF-8"?><billerInfoRequest>"""
    for biller in billers:
        xml_request += f"<billerId>{biller.blr_id}</billerId>"
    xml_request += "</billerInfoRequest>"
    
    response = send_bbps_request(xml_request)
    
    

    if response:
        try:
            root = ET.fromstring(response)
            response_code = root.find("responseCode").text
            if response_code != "000":
                raise HTTPException(status_code=400, detail="Invalid response from API")
            
            billers_data = root.findall("biller")
            for biller_element in billers_data:
                blr_id = biller_element.find("billerId").text
                category = biller_element.find("billerCategory").text
                mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')
                
                mdm_entry = db.query(models.BillerMDM).filter(models.BillerMDM.blr_id == blr_id).first()
                if mdm_entry:
                    mdm_entry.mdm_xml = mdm_xml
                else:
                    mdm_entry = models.BillerMDM(
                        blr_id=blr_id,
                        category=category,
                        mdm_xml=mdm_xml
                    )
                    db.add(mdm_entry)
            
            db.commit()
            return {"message": "MDM data updated successfully for multiple billers"}
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    else:
        raise HTTPException(status_code=500, detail="Failed to fetch response from BBPS API")
