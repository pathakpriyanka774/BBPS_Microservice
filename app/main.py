# import asyncio
import random
import datetime
from typing import Dict
from fastapi import Depends, FastAPI, HTTPException, Response,status
# import time
# from pydantic import BaseModel
from fastapi.params import Body
import requests

from app.models import models
from app.schemas import schemas
from app.core.database import engine,SessionLocal,get_db,Base
from sqlalchemy.orm import Session
import pandas as pd
from app.utils.utils import CCAvenueEncryptDecrypt, NCCAvenueEncryptDecrypt,parse_xml,generate_request_id,get_julian_date,xml_to_dict
import xml.etree.ElementTree as ET
from sqlalchemy.exc import SQLAlchemyError
import re
import xmltodict
import os
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from dotenv import load_dotenv
load_dotenv()
# loadenv()


app =FastAPI()


def generate_reference_no(db: Session):
    while True:
        random_number =str( random.randint(1000000000, 9999999999))
        
        # Check if the generated number already exists
        existing_count = db.query(models.GenerateReferenceNo).filter(
            models.GenerateReferenceNo.reference_no == random_number
        ).count()
        
        if existing_count == 0:
            break  # Exit loop if unique

    # Create a new entry
    createNewEntry = models.GenerateReferenceNo(reference_no=random_number)
    db.add(createNewEntry)
    db.commit()
    db.refresh(createNewEntry)  # Ensure it's updated in session
    
    return createNewEntry.reference_no
    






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


@app.post("/get_biller_info/")
def get_billers(biller:schemas.GetBillerInfoInput,db: Session = Depends(get_db)):
    """Retrieve all billers from the database."""
    billers = db.query(models.Biller).filter(models.Biller.blr_id == biller.billerid ).first()
    if not billers:
        raise HTTPException(status_code=404, detail="No biller found with given biller id")
    
    print(billers)
    return billers




@app.post("/get_biller_mdm/")
def get_billers(biller:schemas.GetBillerInfoInput,db: Session = Depends(get_db)):
    """Retrieve all billers from the database."""
    billers = db.query(models.BillerMDM).filter(models.BillerMDM.blr_id == biller.billerid ).first()
    if not billers:
        raise HTTPException(status_code=404, detail="No biller found with given biller id")
    
    print(billers.mdm_xml)
    

    root = xml_to_dict(parse_xml(billers.mdm_xml))
    
    return root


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
  
   
    BBPS_API_URL = f"{os.getenv('BBPS_API_BASE_URL')}/extMdmCntrl/mdmRequestNew/xml?"
    ACCESS_CODE = os.getenv('ACCESS_CODE')

    INSTITUTE_ID = os.getenv('INSTITUTE_ID')
    VERSION = os.getenv('VERSION')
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



@app.get("/get-all-banks")
def get_banks(db: Session = Depends(get_db)):
    
    try:
        getallbanks = db.query(models.Banks).all()
        
        return {
            "success":True,
            "records": [schemas.Bank.from_orm(bankobj) for bankobj in getallbanks]

        }
        
    except Excption as e:
        return {
            "success":False,
            "message":"Something went wrong please try after some time"
        }
    
@app.post("/get-all-branchs")
def get_banks(bank:schemas.BankBranchIn,db: Session = Depends(get_db)):
    
    try:
        getallbanks = db.query(models.BanksIFSCS).filter(models.BanksIFSCS.bankName==bank.bankName).all()
        
        return {
            "success":True,
            "records": [schemas.BanksIFSCS.from_orm(bankobj) for bankobj in getallbanks]

        }
        
    except Excption as e:
        return {
            "success":False,
            "message":"Something went wrong please try after some time"
        }
    


@app.get("/seed_data/")
def seed_data(db: Session = Depends(get_db)):
    """Retrieve distinct biller categories from the database and insert in bulk."""
    categories = db.query(models.BanksIFSCSCopied).all()

    if not categories:
        return {"success": False, "message": "No records found"}

    new_records = [
        models.BanksIFSCS(
            bankName=record.BANK,
            branch=record.BRANCH,
            ifsc=record.IFSC,
            city1=record.CITY1,
            city2=record.CITY2,
            state=record.STATE,
            phone=record.PHONE,
            stdcode=record.STDCODE,
            address=record.ADDRESS
            # stored_date=record.create_date
        ) 
        for record in categories
    ]

    db.bulk_save_objects(new_records)
    db.commit()

    return {"success": True, "message": f"{len(new_records)} records saved successfully"}


            


@app.get("/get-mdm/")
def get_mdm(billerID:str, db: Session = Depends(get_db)):
    
    """Update MDM category-wise by sending requests to BBPS API."""
    # print(billerCategory)
    

    xml_request = """<?xml version="1.0" encoding="UTF-8"?><billerInfoRequest>"""
    # for biller in billers:
    xml_request += f"<billerId>{billerID}</billerId>"
    xml_request += "</billerInfoRequest>"
    
    response = send_bbps_request(xml_request)
    
    

    if response:
        
        print("response is",response)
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
                
                
                # print(blr_id,category,mdm_xml)
                
                
# )
                
            #     mdm_entry = db.query(models.BillerMDM).filter(models.BillerMDM.blr_id == blr_id).first()
            #     if mdm_entry:
            #         mdm_entry.mdm_xml = mdm_xml
            #     else:
            #         mdm_entry = models.BillerMDM(
            #             blr_id=blr_id,
            #             category=category,
            #             mdm_xml=mdm_xml
            #         )
            #         db.add(mdm_entry)
            
            # db.commit()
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
            # update_large_mdms()
            pass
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






# @app.post("/fetch-bill/")
# def fetch_bill(fetchbilldata:schemas.FetchBill,
#     db: Session = Depends(get_db)
# ) -> Dict:

#     """Fetch bill details from BBPS API"""

#     result = {}

#     try:
        
   
        
#         # urldata=fetchbilldata.urldata
#         urldata="""<paramInfo>
#                 <paramName>Vehicle Registration Number</paramName>
#                 <dataType>ALPHANUMERIC</dataType>
#                 <isOptional>false</isOptional>
#                 <minLength>5</minLength>
#                 <maxLength>20</maxLength>
#                 <regEx>^[0-9a-zA-Z]{5,20}$</regEx>
#                 <visibility>true</visibility>
#             </paramInfo>"""
            
#         mobile=fetchbilldata.mobile
#         billerid=fetchbilldata.billerid
        
#         # getBiller=db.query(models.Biller).filter(models.Biller.blr_id==billerid).first()
#         # if not getBiller:
#         #     raise HTTPException(status_code=404,detail=f"Biller with {billerid} not found")
#         # return {"data":post}
#         # return post
    
#         request_id=generate_request_id()
        
        
#         BBPS_API_URL = f"{os.getenv('BBPS_API_BASE_URL')}/extMdmCntrl/billFetchRequest/xml?"
#         ACCESS_CODE = os.getenv('ACCESS_CODE')

#         INSTITUTE_ID = os.getenv('INSTITUTE_ID')
#         VERSION = os.getenv('VERSION')
        
     
#         inputdata = ""
#         for param in urldata.split('&'):
#             key_value = param.split('=')
#             if len(key_value) == 2:
#                 param_name, param_value = key_value
#                 inputdata += f"<input><paramName>{param_name}</paramName><paramValue>{param_value}</paramValue></input>"
#         # print(inputdata)
        
  
        
#         xml_request = f"""<?xml version="1.0" encoding="UTF-8"?><billFetchRequest><agentId>CC01AV27MOBU00000001</agentId><agentDeviceInfo><ip>54.86.50.139</ip><initChannel>MOB</initChannel><imei>869090044829845</imei><app>AIAPP</app><os>Android</os><mac>00-16-3E-D3-B5-86</mac></agentDeviceInfo><customerInfo><customerMobile>{mobile}</customerMobile><customerEmail></customerEmail><customerAdhaar></customerAdhaar><customerPan></customerPan></customerInfo><billerId>{billerid}</billerId><inputParams>{inputdata}</inputParams></billFetchRequest>"""

#         nwreq=NCCAvenueEncryptDecrypt()
#         encrypted_request=nwreq.encrypt(xml_request)

#         url = f"{BBPS_API_URL}accessCode={ACCESS_CODE}&encRequest={encrypted_request}&requestId={request_id}&ver={VERSION}&instituteId={INSTITUTE_ID}"
#         headers = {"Content-Type": "application/xml"}
   
#         response = requests.post(url, data=encrypted_request, headers=headers, verify=False)

#         if response.status_code != 200:
            
#             raise HTTPException(status_code=response.status_code, detail="BBPS API Request Failed")

#         # print(response.text)
        
#         decrypted_response=nwreq.decrypt(response.text)
#         print('response is',decrypted_response)

#         if "Decryption error" in decrypted_response:
#             raise HTTPException(status_code=400, detail="Invalid response decryption")
#         else:
           

#         # Step 6: Parse the XML response
#             root = ET.fromstring(decrypted_response)
#             response_code = root.find("responseCode").text

#             if response_code != "000":
#                 getErrInfo=root.find("errorInfo").find("error").find("errorMessage").text
#                 print(getErrInfo)
#                 # errorMessage
#                 return {
#                     "status_code":400,
#                     "detail":f"{getErrInfo}"
#                 }
          
#             response_data = ET.tostring(root, encoding='utf-8').decode('utf-8')
            
            
            
#             getb=[]
         

#             biller_response = {}
#             biller_element = root.find("billerResponse")
#             if biller_element is not None:
#                 for child in biller_element:
#                     biller_response[child.tag] = child.text

#             # Extract additionalInfo
#             additional_info = {}
#             additional_info_element = root.find("additionalInfo")
#             if additional_info_element is not None:
#                 for info in additional_info_element.findall("info"):
#                     info_name = info.find("infoName").text
#                     info_value = info.find("infoValue").text
#                     additional_info[info_name] = info_value
                            
#             getb.append({
#                 "billerResponse":biller_response,
#                 "additionalInfo":additional_info
#             })
#                 # mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')
                
        
#             # biller_list.append(biller_data)
     
#             doesItAlreadyExist = db.query(models.BillFetchedByUser).filter(
#                 models.BillFetchedByUser.mobile_number == mobile,
#                 models.BillFetchedByUser.fetched_by == '1',
#                 models.BillFetchedByUser.blr_id == getBiller.blr_id
#             )
            

#             getbilldata=doesItAlreadyExist.first()
#             if not getbilldata:
#                 try:
#                     new_fetch=models.BillFetchedByUser(fetched_by='1',mobile_number=mobile,reference_no=request_id,blr_id=getBiller.blr_id,category=getBiller.blr_category_name,bill_response_xml=response_data)
#                     db.add(new_fetch)
#                     db.commit()
#                     db.refresh(new_fetch)
#                     # db.commit()
#                     return {"message": "Bill fetched successfully", "response": getb,'objid':new_fetch.id}
#                 except SQLAlchemyError as e:
#                     db.rollback()
#                     raise HTTPException(status_code=500, detail=f"Database update failed: {str(e)}")

            
#             try:
#                 doesItAlreadyExist.update(
#                     {"bill_response_xml": response_data,"reference_no":request_id}, 
#                     synchronize_session=False
#                 )
#                 db.commit()
#             except SQLAlchemyError as e:
#                 db.rollback()
#                 raise HTTPException(status_code=500, detail=f"Database update failed: {str(e)}")
                    
#             print(response_data)
        

#             return {"message": "Bill fetched successfully", "response": getb,'objid':getbilldata.id}

#     except Exception as e:
#         print(str(e))
#         # db.rollback()
#         raise HTTPException(status_code=400, detail=str(e))
    
 

@app.post("/fetch-bill-test/")
def fetch_bill(fetchbilldata:schemas.FetchBill,
    db: Session = Depends(get_db)
) -> Dict:

    """Fetch bill details from BBPS API"""

    result = {}

    try:
        
   
        
        urldata=fetchbilldata.urldata

        mobile=fetchbilldata.mobile
        billerid=fetchbilldata.billerid
        request_id=generate_request_id()        
        BBPS_API_URL = f"{os.getenv('BBPS_API_BASE_URL')}/extBillCntrl/billFetchRequest/xml?"
        ACCESS_CODE = os.getenv('ACCESS_CODE')

        INSTITUTE_ID = os.getenv('INSTITUTE_ID')
        VERSION = os.getenv('VERSION')
        inputdata = ""
        for param in urldata.split('&'):
            key_value = param.split('=')
            if len(key_value) == 2:
                param_name, param_value = key_value
                inputdata += f"<input><paramName>{param_name}</paramName><paramValue>{param_value}</paramValue></input>"

        xml_request = f"""<?xml version="1.0" encoding="UTF-8"?><billFetchRequest><agentId>CC01RA06MOBBAK034763</agentId><agentDeviceInfo><ip>160.187.80.173</ip><initChannel>MOB</initChannel><imei>000000000000000</imei><app>AIAPP</app><os>Android</os><mac>00-16-3E-D3-B5-86</mac></agentDeviceInfo><customerInfo><customerMobile>{mobile}</customerMobile><customerEmail></customerEmail><customerAdhaar></customerAdhaar><customerPan></customerPan></customerInfo><billerId>{billerid}</billerId><inputParams>{inputdata}</inputParams></billFetchRequest>"""

        nwreq=NCCAvenueEncryptDecrypt()
        encrypted_request=nwreq.encrypt(xml_request)

        url = f"{BBPS_API_URL}accessCode={ACCESS_CODE}&encRequest={encrypted_request}&requestId={request_id}&ver={VERSION}&instituteId={INSTITUTE_ID}"
        headers = {"Content-Type": "application/xml"}
   
        response = requests.post(url, data=encrypted_request, headers=headers)

        if response.status_code != 200:
            
            raise HTTPException(status_code=response.status_code, detail="BBPS API Request Failed")

        # print(response.text)
        
        decrypted_response=nwreq.decrypt(response.text)
        print('response is',decrypted_response)

        if "Decryption error" in decrypted_response:
            print("came here ============>")
            raise HTTPException(status_code=400, detail="Invalid response decryption")
        else:
           

        # Step 6: Parse the XML response
            root = ET.fromstring(decrypted_response)
            response_code = root.find("responseCode").text

            if response_code != "000":
                getErrInfo=root.find("errorInfo").find("error").find("errorMessage").text
                print(getErrInfo)
                # errorMessage
                return {
                    "status_code":400,
                    "detail":f"{getErrInfo}"
                }
          
            response_data = ET.tostring(root, encoding='utf-8').decode('utf-8')
            
            
            
            getb=[]
         

            biller_response = {}
            biller_element = root.find("billerResponse")
            if biller_element is not None:
                for child in biller_element:
                    biller_response[child.tag] = child.text

            # Extract additionalInfo
            additional_info = {}
            additional_info_element = root.find("additionalInfo")
            if additional_info_element is not None:
                for info in additional_info_element.findall("info"):
                    info_name = info.find("infoName").text
                    info_value = info.find("infoValue").text
                    additional_info[info_name] = info_value
                            
            getb.append({
                "billerResponse":biller_response,
                "additionalInfo":additional_info
            })
                # mdm_xml = ET.tostring(biller_element, encoding='utf-8').decode('utf-8')
                
        
            # biller_list.append(biller_data)
     
            # doesItAlreadyExist = db.query(models.BillFetchedByUser).filter(
            #     models.BillFetchedByUser.mobile_number == mobile,
            #     models.BillFetchedByUser.fetched_by == '1',
            #     models.BillFetchedByUser.blr_id == getBiller.blr_id
            # )
            

            # getbilldata=doesItAlreadyExist.first()
            # if not getbilldata:
            #     try:
            #         new_fetch=models.BillFetchedByUser(fetched_by='1',mobile_number=mobile,reference_no=request_id,blr_id=getBiller.blr_id,category=getBiller.blr_category_name,bill_response_xml=response_data)
            #         db.add(new_fetch)
            #         db.commit()
            #         db.refresh(new_fetch)
            #         # db.commit()
            #         return {"message": "Bill fetched successfully", "response": getb,'objid':new_fetch.id}
            #     except SQLAlchemyError as e:
            #         db.rollback()
            #         raise HTTPException(status_code=500, detail=f"Database update failed: {str(e)}")

            
            # try:
            #     doesItAlreadyExist.update(
            #         {"bill_response_xml": response_data,"reference_no":request_id}, 
            #         synchronize_session=False
            #     )
            #     db.commit()
            # except SQLAlchemyError as e:
            #     db.rollback()
            #     raise HTTPException(status_code=500, detail=f"Database update failed: {str(e)}")
                    
            # print(response_data)
        

            return {"message": "Bill fetched successfully", "response": getb,'objid':getbilldata.id}

    except Exception as e:
        print(str(e))
        # db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
 

def remove_whitespace_between_tags(xml_string):
    # Remove spaces, newlines, and tabs between tags
    cleaned_xml = re.sub(r">\s+<", "><", xml_string)
    return cleaned_xml   
 
 
@app.post("/pay-bill-test/")
def pay_bill(paybill:schemas.PayBill,
    db: Session = Depends(get_db)
) -> Dict:

    """Fetch bill details from BBPS API"""

    result = {}

    try:
        
        # getBillerData=db.query(models.BillerMDM).filter(models.BillerMDM.blr_id==paybill.billerid).first()
        # if not getBillerData:
        #     raise HTTPException(status_code=404,detail=f"incorrect biller id")
        
        # getBiller=db.query(models.BillFetchedByUser).filter(models.BillFetchedByUser.id==paybill.fetchBillId).first()
        # if not getBiller:
        #     raise HTTPException(status_code=404,detail=f"Please fetch the bill first")
        
        
        
        
        bill_response_xml="""
                    <biller>
                        <billerId>AXIS00000NAT31</billerId>
                        <billerAliasName>Axis Bank FASTag</billerAliasName>
                        <billerName>Axis Bank Fastag</billerName>
                        <billerCategory>Fastag</billerCategory>
                        <billerAdhoc>false</billerAdhoc>
                        <billerCoverage>IND</billerCoverage>
                        <billerFetchRequiremet>MANDATORY</billerFetchRequiremet>
                        <billerPaymentExactness>Exact and above</billerPaymentExactness>
                        <billerSupportBillValidation>NOT_SUPPORTED</billerSupportBillValidation>
                        <supportPendingStatus>No</supportPendingStatus>
                        <supportDeemed>Yes</supportDeemed>
                        <billerStatus>ACTIVE</billerStatus>
                        <billerTimeout></billerTimeout>
                        <billerInputParams>
                            <paramInfo>
                                <paramName>Vehicle Registration Number / Wallet Number</paramName>
                                <dataType>ALPHANUMERIC</dataType>
                                <isOptional>false</isOptional>
                                <minLength>8</minLength>
                                <maxLength>20</maxLength>
                                <visibility>true</visibility>
                            </paramInfo>
                        </billerInputParams>
                        <billerAdditionalInfo>
                            <paramInfo>
                                <paramName>Maximum Permissible Recharge Amount</paramName>
                            </paramInfo>
                            <paramInfo>
                                <paramName>Tag Status</paramName>
                            </paramInfo>
                            <paramInfo>
                                <paramName>Wallet Balance</paramName>
                            </paramInfo>
                        </billerAdditionalInfo>
                        <billerAmountOptions>BASE_BILL_AMOUNT,,,</billerAmountOptions>
                        <billerPaymentModes>
                            <paymentModeInfo>
                                <paymentMode>Internet Banking</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>Debit Card</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>Credit Card</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>Prepaid Card</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>IMPS</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>UPI</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>Wallet</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>NEFT</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>AEPS</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                            <paymentModeInfo>
                                <paymentMode>Account Transfer</paymentMode>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentModeInfo>
                        </billerPaymentModes>
                        <billerDescription>Please enter a valid Vehicle Number without spaces (e.g.AB01AB1234) OR Wallet Number. The vehicle number must be tagged to the FASTAG issued by the same bank.</billerDescription>
                        <rechargeAmountInValidationRequest></rechargeAmountInValidationRequest>
                        <billerPaymentChannels>
                            <paymentChannelInfo>
                                <paymentChannelName>INT</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>INTB</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>MOB</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>MOBB</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>POS</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>MPOS</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>ATM</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>BNKBRNCH</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>KIOSK</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>AGT</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                            <paymentChannelInfo>
                                <paymentChannelName>BSC</paymentChannelName>
                                <minAmount>100</minAmount>
                                <maxAmount>10000000</maxAmount>
                            </paymentChannelInfo>
                        </billerPaymentChannels>
                        <billerAdditionalInfoPayment/>
                        <planAdditionalInfo/>
                        <planMdmRequirement>NOT_SUPPORTED</planMdmRequirement>
                        <billerResponseType>SINGLE</billerResponseType>
                        <billerPlanResponseParams/>
                        <interchangeFeeCCF1>
                            <feeCode>CCF1</feeCode>
                            <feeDirection>C2B</feeDirection>
                            <flatFee>0</flatFee>
                            <percentFee>0.00</percentFee>
                            <feeMinAmt>1</feeMinAmt>
                            <feeMaxAmt>2147483647</feeMaxAmt>
                        </interchangeFeeCCF1>
                    </biller>
                """
               
        getBillRes=remove_whitespace_between_tags(bill_response_xml)
    
        request_id=generate_request_id()
    
    
        BBPS_API_URL = f"{os.getenv('BBPS_API_BASE_URL')}/extBillPayCntrl/billPayRequest/xml?"
        ACCESS_CODE = os.getenv('ACCESS_CODE')

        INSTITUTE_ID = os.getenv('INSTITUTE_ID')
        VERSION = os.getenv('VERSION')
        
        urldata=paybill.urldata
        mobile=paybill.mobile
        billerid=paybill.billerid
        amount=int(paybill.amount)*100    # request_id=generate_request_id()
        
        # print(urldata,mobile,billerid,request_id)
        # Step 2: Construct input XML request for BBPS
        inputdata = ""
        for param in urldata.split('&'):
            key_value = param.split('=')
            if len(key_value) == 2:
                param_name, param_value = key_value
                inputdata += f"<input><paramName>{param_name}</paramName><paramValue>{param_value}</paramValue></input>"
        # print(inputdata)

        biller_adhoc = ET.fromstring(bill_response_xml).find("billerAdhoc").text
        print("biller adhoc is",biller_adhoc)
        
        root=ET.fromstring(bill_response_xml)
        
        print("root is",root)
        biller_response = root.find("billerResponse")
        additional_info = root.find("billerAdditionalInfo")
        
        
        print("====",biller_response,additional_info)
        
        biller_response_tree = ET.ElementTree(biller_response)
        biller_response_str = ET.tostring(biller_response, encoding='unicode')
        
        additional_info_tree = ET.ElementTree(additional_info)
        additional_info_str = ET.tostring(additional_info, encoding='unicode')
        
       
        try:
            custemail='amrevrp@gmail.com'
            # print('biller response is',getBillRes)
            xml_request = f"""<?xml version="1.0" encoding="UTF-8"?><billPaymentRequest><agentId>CC01AV27MOBU00000001</agentId><billerAdhoc>{biller_adhoc}</billerAdhoc><agentDeviceInfo><ip>54.86.50.139</ip><initChannel>MOB</initChannel><imei>869090044829845</imei><app>AIAPP</app><os>Android</os><mac>00-16-3E-D3-B5-86</mac></agentDeviceInfo><customerInfo><customerMobile>{mobile}</customerMobile><customerEmail>{custemail}</customerEmail><customerAdhaar></customerAdhaar><customerPan></customerPan></customerInfo><billerId>{billerid}</billerId><inputParams>{inputdata}</inputParams>{biller_response_str}{additional_info_str}<amountInfo><amount>{str(amount)}</amount><currency>356</currency><custConvFee>0</custConvFee><amountTags></amountTags></amountInfo><paymentMethod><paymentMode>UPI</paymentMode><quickPay>N</quickPay><splitPay>N</splitPay></paymentMethod><paymentInfo><info><infoName>VPA</infoName><infoValue>9069696869@ybl</infoValue></info></paymentInfo></billPaymentRequest>"""
                
            xml_request=remove_whitespace_between_tags(xml_request)


            nwreq=NCCAvenueEncryptDecrypt()
            encrypted_request=nwreq.encrypt(xml_request)
            
            if biller_adhoc == 'false':
                referenceno=getBiller.reference_no
                
            else:
                referenceno=request_id
            
            url = f"{BBPS_API_URL}accessCode={ACCESS_CODE}&encRequest={encrypted_request}&requestId={referenceno}&ver={VERSION}&instituteId={INSTITUTE_ID}"
            # print('url is',url)
            
            headers = {"Content-Type": "application/xml"}
            
            # =================================================================================

            response = requests.post(url, data=encrypted_request, headers=headers)

            # print(response)

            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="BBPS API Request Failed")

            decrypted_response=nwreq.decrypt(response.text)
            # =======================================================================================
           

            if "Decryption error" in decrypted_response:
                raise HTTPException(status_code=400, detail="Invalid response decryption")
            else:
            

            # Step 6: Parse the XML response
                root = ET.fromstring(decrypted_response)
                response_code = root.find("responseCode").text

                if response_code != "000":
                    print(decrypted_response)
                    raise HTTPException(status_code=400, detail={
                        "status":False,
                        "responseCode":response_code,
                        "errorMessage":root.find("errorInfo").find("error").find("errorMessage").text
                        
                    })

                # Step 7: Save response data to database
                response_data = ET.tostring(root, encoding='utf-8').decode('utf-8')
                response_data_new = ET.fromstring(decrypted_response)
                # print(response_data)
                print("reference id is",response_data_new.find("responseReason").text,response_data_new.find("txnRefId").text,response_data_new.find("approvalRefNumber").text)
                
                # print(response_data)
                input_params = []
                for input_elem in response_data_new.findall(".//input"):
                    param_name = input_elem.find("paramName").text if input_elem.find("paramName") is not None else None
                    param_value = input_elem.find("paramValue").text if input_elem.find("paramValue") is not None else None
                    
                    if param_name and param_value:
                        input_params.append({param_name: param_value})
                                
                                
                
                newRecord=models.BBPSTransactions(
                    client = paybill.client_id,
                    user_mobileno = paybill.user_mobile,
                    user_fullname = paybill.user_fullname,
                    amount = paybill.amount,
                   
                    transaction_status = True,

                    # Store recharge_reference_no in IST
                    internal_reference_no=generate_reference_no(db),
                    sent_reference_no=paybill.referenceno,
                    approvalRefNumber=response_data_new.find("approvalRefNumber").text,
                    transaction_reference_no = response_data_new.find("txnRefId").text,
                    transaction_xml_response = response_data
                    
                )
                db.add(newRecord)
                db.commit()
                db.refresh(newRecord)
            

                return {"message": "Bill Paid successfully",
                        "data": { 
                            "reference_no":newRecord.internal_reference_no,
                            "transReferenceNo":newRecord.transaction_reference_no,
                            "transaction_status":response_data_new.find("responseReason").text,
                            "CustomerName":response_data_new.find("RespCustomerName").text if response_data_new.find("RespCustomerName").text else "NA",
                            "convenience_fees": (float(response_data_new.find("CustConvFee").text)/100) if response_data_new.find("CustConvFee").text else 0,
                            "bill_paid_amount":(float(response_data_new.find("RespAmount").text)/100) if response_data_new.find("RespAmount").text else 0,
                            "passed_params":input_params

                            
                            
                            }}

        except Exception as e:
            print(str(e))
            raise HTTPException(status_code=400, detail=str(e))

    
    except Exception as e:
        # db.rollback()
        print(str(e))
        raise HTTPException(status_code=400, detail=str(e))
    
    
 
 
 
  
# @app.post("/pay-bill/")
# def pay_bill(paybill:schemas.PayBill,
#     db: Session = Depends(get_db)
# ) -> Dict:

#     """Fetch bill details from BBPS API"""

#     result = {}

#     try:
        
#         getBillerData=db.query(models.BillerMDM).filter(models.BillerMDM.blr_id==paybill.billerid).first()
#         if not getBillerData:
#             raise HTTPException(status_code=404,detail=f"incorrect biller id")
        
#         getBiller=db.query(models.BillFetchedByUser).filter(models.BillFetchedByUser.id==paybill.fetchBillId).first()
#         if not getBiller:
#             raise HTTPException(status_code=404,detail=f"Please fetch the bill first")
        
        

        
#         getBillRes=remove_whitespace_between_tags(getBiller.bill_response_xml)
    
#         request_id=generate_request_id()
    
    
#         BBPS_API_URL = f"{os.getenv('BBPS_API_BASE_URL')}/extMdmCntrl/billPayRequest/xml?"
#         ACCESS_CODE = os.getenv('ACCESS_CODE')

#         INSTITUTE_ID = os.getenv('INSTITUTE_ID')
#         VERSION = os.getenv('VERSION')
        
#         urldata=paybill.urldata
#         mobile=paybill.user_mobile
#         billerid=paybill.billerid
#         amount=int(paybill.amount)*100    # request_id=generate_request_id()
        
#         # print(urldata,mobile,billerid,request_id)
#         # Step 2: Construct input XML request for BBPS
#         inputdata = ""
#         for param in urldata.split('&'):
#             key_value = param.split('=')
#             if len(key_value) == 2:
#                 param_name, param_value = key_value
#                 inputdata += f"<input><paramName>{param_name}</paramName><paramValue>{param_value}</paramValue></input>"
#         # print(inputdata)
        
        
     
#         biller_adhoc = ET.fromstring(getBillerData.mdm_xml).find("billerAdhoc").text
     
        
#         root=ET.fromstring(getBiller.bill_response_xml)
#         biller_response = root.find("billerResponse")
#         additional_info = root.find("additionalInfo")
        
        

#         biller_response_tree = ET.ElementTree(biller_response)
#         biller_response_str = ET.tostring(biller_response, encoding='unicode')
        
#         additional_info_tree = ET.ElementTree(additional_info)
#         additional_info_str = ET.tostring(additional_info, encoding='unicode')


        
#         try:
#             custemail='amrevrp@gmail.com'
#             # print('biller response is',getBillRes)
#             xml_request = f"""<?xml version="1.0" encoding="UTF-8"?><billPaymentRequest><agentId>CC01AV27MOBU00000001</agentId><billerAdhoc>{biller_adhoc}</billerAdhoc><agentDeviceInfo><ip>54.86.50.139</ip><initChannel>MOB</initChannel><imei>869090044829845</imei><app>AIAPP</app><os>Android</os><mac>00-16-3E-D3-B5-86</mac></agentDeviceInfo><customerInfo><customerMobile>{mobile}</customerMobile><customerEmail>{custemail}</customerEmail><customerAdhaar></customerAdhaar><customerPan></customerPan></customerInfo><billerId>{billerid}</billerId><inputParams>{inputdata}</inputParams>{biller_response_str}{additional_info_str}<amountInfo><amount>{str(amount)}</amount><currency>356</currency><custConvFee>0</custConvFee><amountTags></amountTags></amountInfo><paymentMethod><paymentMode>UPI</paymentMode><quickPay>N</quickPay><splitPay>N</splitPay></paymentMethod><paymentInfo><info><infoName>VPA</infoName><infoValue>9069696869@ybl</infoValue></info></paymentInfo></billPaymentRequest>"""
                
#             xml_request=remove_whitespace_between_tags(xml_request)


#             nwreq=NCCAvenueEncryptDecrypt()
#             encrypted_request=nwreq.encrypt(xml_request)
            
#             if biller_adhoc == 'false':
#                 referenceno=getBiller.reference_no
                
#             else:
#                 referenceno=request_id
            
#             url = f"{BBPS_API_URL}accessCode={ACCESS_CODE}&encRequest={encrypted_request}&requestId={referenceno}&ver={VERSION}&instituteId={INSTITUTE_ID}"
#             # print('url is',url)
            
#             headers = {"Content-Type": "application/xml"}
            
#             # =================================================================================

#             response = requests.post(url, data=encrypted_request, headers=headers)

#             # print(response)

#             if response.status_code != 200:
#                 raise HTTPException(status_code=response.status_code, detail="BBPS API Request Failed")

#             decrypted_response=nwreq.decrypt(response.text)
#             # =======================================================================================
           

#             if "Decryption error" in decrypted_response:
#                 raise HTTPException(status_code=400, detail="Invalid response decryption")
#             else:
            

#             # Step 6: Parse the XML response
#                 root = ET.fromstring(decrypted_response)
#                 response_code = root.find("responseCode").text

#                 if response_code != "000":
#                     print(decrypted_response)
#                     raise HTTPException(status_code=400, detail={
#                         "status":False,
#                         "responseCode":response_code,
#                         "errorMessage":root.find("errorInfo").find("error").find("errorMessage").text
                        
#                     })

#                 # Step 7: Save response data to database
#                 response_data = ET.tostring(root, encoding='utf-8').decode('utf-8')
#                 response_data_new = ET.fromstring(decrypted_response)
#                 # print(response_data)
#                 print("reference id is",response_data_new.find("responseReason").text,response_data_new.find("txnRefId").text,response_data_new.find("approvalRefNumber").text)
                
#                 # print(response_data)
#                 input_params = []
#                 for input_elem in response_data_new.findall(".//input"):
#                     param_name = input_elem.find("paramName").text if input_elem.find("paramName") is not None else None
#                     param_value = input_elem.find("paramValue").text if input_elem.find("paramValue") is not None else None
                    
#                     if param_name and param_value:
#                         input_params.append({param_name: param_value})
                                
                                
                
#                 newRecord=models.BBPSTransactions(
#                     client = paybill.client_id,
#                     user_mobileno = paybill.user_mobile,
#                     user_fullname = paybill.user_fullname,
#                     amount = paybill.amount,
                   
#                     transaction_status = True,

#                     # Store recharge_reference_no in IST
#                     internal_reference_no=generate_reference_no(db),
#                     sent_reference_no=paybill.referenceno,
#                     approvalRefNumber=response_data_new.find("approvalRefNumber").text,
#                     transaction_reference_no = response_data_new.find("txnRefId").text,
#                     transaction_xml_response = response_data
                    
#                 )
#                 db.add(newRecord)
#                 db.commit()
#                 db.refresh(newRecord)
            

#                 return {"message": "Bill Paid successfully",
#                         "data": { 
#                             "reference_no":newRecord.internal_reference_no,
#                             "transReferenceNo":newRecord.transaction_reference_no,
#                             "transaction_status":response_data_new.find("responseReason").text,
#                             "CustomerName":response_data_new.find("RespCustomerName").text if response_data_new.find("RespCustomerName").text else "NA",
#                             "convenience_fees": (float(response_data_new.find("CustConvFee").text)/100) if response_data_new.find("CustConvFee").text else 0,
#                             "bill_paid_amount":(float(response_data_new.find("RespAmount").text)/100) if response_data_new.find("RespAmount").text else 0,
#                             "passed_params":input_params

                            
                            
#                             }}

#         except Exception as e:
#             print(str(e))
#             raise HTTPException(status_code=400, detail=str(e))

    
#     except Exception as e:
#         # db.rollback()
#         print(str(e))
#         raise HTTPException(status_code=400, detail=str(e))
    
    
    
