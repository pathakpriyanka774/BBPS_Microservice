"""
Async optimized BBPS API integration service.
Uses httpx for async HTTP requests with connection pooling.
"""

import logging
from datetime import datetime
from typing import Optional, List
import httpx
import xml.etree.ElementTree as ET

from app.utils.utils import CCAvenueEncryptDecrypt, generate_request_id
from app.core.settings import settings
from app.exceptions import BBPSException

logger = logging.getLogger(__name__)

# Async HTTP client with connection pooling
_http_client: Optional[httpx.AsyncClient] = None


async def get_http_client() -> httpx.AsyncClient:
    """Get or create async HTTP client with connection pooling."""
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0, connect=10.0),
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
            verify=False,  # TODO: Enable SSL verification in production
        )
    return _http_client


async def close_http_client():
    """Close the HTTP client."""
    global _http_client
    if _http_client:
        await _http_client.aclose()
        _http_client = None


class AsyncBBPSAPIService:
    """Async service for interacting with BBPS API."""

    def __init__(self):
        self.base_url = settings.BBPS_BASE_URL
        self.access_code = settings.ACCESS_CODE
        self.institute_id = settings.INSTITUTE_ID
        self.version = settings.VERSION
        self.encryptor = CCAvenueEncryptDecrypt()

    async def send_request(
        self,
        path: str,
        xml_request: str,
        save_response: bool = False
    ) -> Optional[str]:
        """
        Encrypt and send async request to BBPS API.

        Args:
            path: API endpoint path
            xml_request: XML request string
            save_response: Whether to save response to file

        Returns:
            Decrypted response string or None if failed

        Raises:
            BBPSException: If request fails
        """
        try:
            # Encrypt request
            encrypted_request = self.encryptor.encrypt(xml_request)
            request_id = generate_request_id()
            
            # BBPS Request URL: https://api.billavenue.com/billpay/extBillCntrl/billFetchRequest/xml?accessCode=AVFD90XT81YE18GOHH&requestId=d14e4c7eAa5adA413dA9a34A98023150407&ver=1.0&instituteId=RA06

            # Build URL
            url = (
                f"{self.base_url}/{path}/xml?"
                f"accessCode={self.access_code}&encRequest={encrypted_request}&requestId={request_id}"
                f"&ver={self.version}&instituteId={self.institute_id}"
            )
            
            # print("BBPS Request URL:", url)

            headers = {"Content-Type": "application/xml"}

            logger.info(f"Sending async BBPS request with ID: {request_id}")

            # Get async client and send request
            client = await get_http_client()
            response = await client.post(
                url,
                content=encrypted_request,
                headers=headers,
            )

            if response.status_code != 200:
                # print(response)
                logger.error(f"BBPS API returned status code: {response.status_code,response.text}")
                raise BBPSException(
                    message=f"BBPS API request failed with status {response.status_code}",
                    status_code=500,
                )

            # Decrypt response
            decrypted_response = self.encryptor.decrypt(response.text)

            if not decrypted_response:
                logger.error("Failed to decrypt BBPS response")
                raise BBPSException(
                    message="Failed to decrypt BBPS response",
                    status_code=500,
                )

            # Optionally save response to file
            if save_response:
                await self._save_response(decrypted_response)

            logger.info(f"BBPS request {request_id} completed successfully")
            return decrypted_response

        except httpx.RequestError as e:
            logger.error(f"Network error during BBPS request: {e}", exc_info=True)
            raise BBPSException(
                message="Network error communicating with BBPS API",
                status_code=500,
            )
        except BBPSException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during BBPS request: {e}", exc_info=True)
            raise BBPSException(
                message=f"Error communicating with BBPS API: {str(e)}",
                status_code=500,
            )

    async def _save_response(self, response: str) -> None:
        """Save BBPS response to file asynchronously."""
        import aiofiles
        try:
            file_name = f"bbps_response_{datetime.now().strftime('%Y%m%d%H%M%S')}.xml"
            async with aiofiles.open(file_name, "w", encoding="utf-8") as file:
                await file.write(response)
            logger.info(f"BBPS response saved to {file_name}")
        except Exception as e:
            logger.warning(f"Failed to save BBPS response to file: {e}")

    async def get_biller_mdm(self, biller_ids: List[str]) -> str:
        """
        Get biller MDM (Master Data Management) information.

        Args:
            biller_ids: List of biller IDs

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?><billerInfoRequest>'
        for biller_id in biller_ids:
            xml_request += f"<billerId>{biller_id}</billerId>"
        xml_request += "</billerInfoRequest>"

        return await self.send_request("extMdmCntrl/mdmRequestNew", xml_request)

    # async def fetch_bill(
    #     self,
    #     agent_id: str,
    #     agent_device_info: dict,
    #     customer_info: dict,
    #     biller_info: dict,
    #     amount: Optional[str] = None,
    # ) -> str:
    #     """
    #     Fetch bill from BBPS API.

    #     Args:
    #         agent_id: Agent ID
    #         agent_device_info: Device information
    #         customer_info: Customer information
    #         biller_info: Biller information
    #         amount: Bill amount (optional)

    #     Returns:
    #         XML response string
    #     """
    #     xml_request = self._build_fetch_bill_xml(
    #         agent_id, agent_device_info, customer_info, biller_info, amount
    #     )
    #     return await self.send_request("extBillCntrl/billFetchRequest", xml_request, save_response=True)

    async def fetch_bill(
        self,
        agent_id: str,
        agent_device_info: dict,
        customer_info: dict,
        biller_id: str,
        input_params: dict,
    ) -> str:
        """
        Fetch bill from BBPS API.

        Args:
            agent_id: Agent ID
            agent_device_info: Device information (ip, initChannel, app, os, imei, mac)
            customer_info: Customer information (customerMobile, customerEmail)
            biller_id: Biller ID (14 chars)
            input_params: Input parameters as dict {paramName: paramValue}

        Returns:
            XML response string
        """
        xml_request = self._build_fetch_bill_xml(
            agent_id, agent_device_info, customer_info, biller_id, input_params
        )
        return await self.send_request("extBillCntrl/billFetchRequest", xml_request, save_response=True)






    async def pay_bill(
        self,
        agent_id: str,
        agent_device_info: dict,
        customer_info: dict,
        biller_info: dict,
        payment_info: dict,
    ) -> str:
        """
        Process bill payment via BBPS API.

        Args:
            agent_id: Agent ID
            agent_device_info: Device information
            customer_info: Customer information
            biller_info: Biller information
            payment_info: Payment information

        Returns:
            XML response string
        """
        xml_request = self._build_pay_bill_xml(
            agent_id, agent_device_info, customer_info, biller_info, payment_info
        )
        return await self.send_request("extBillPayCntrl/billPayRequest", xml_request, save_response=True)

    async def get_transaction_status(
        self,
        tracking_ref_id: str,
        tracking_type: str = "BY_TRACKING_REF_ID",
    ) -> str:
        """
        Get transaction status from BBPS API.

        Args:
            tracking_ref_id: The tracking reference ID or transaction ref ID
            tracking_type: Type of tracking - BY_TRACKING_REF_ID or BY_TXN_REF_ID

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?>'
        xml_request += "<transactionStatusRequest>"
        xml_request += f"<trackingRefId>{tracking_ref_id}</trackingRefId>"
        xml_request += f"<trackingType>{tracking_type}</trackingType>"
        xml_request += "</transactionStatusRequest>"

        return await self.send_request("transactionStatus/fetchInfo", xml_request)

    async def register_complaint(
        self,
        txn_ref_id: str,
        complaint_type: str,
        complaint_desc: str,
        participant_type: str,
        participant_id: str,
        complaint_disposition: Optional[str] = None,
        service_reason: Optional[str] = None,
    ) -> str:
        """
        Register a complaint with BBPS.

        Args:
            txn_ref_id: Transaction reference ID
            complaint_type: Type of complaint (TRANSACTION, SERVICE)
            complaint_desc: Description of the complaint
            participant_type: Type of participant (AGENT, COU)
            participant_id: ID of the participant
            complaint_disposition: Disposition code
            service_reason: Service reason code

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?>'
        xml_request += "<complaintRegistration>"
        xml_request += f"<txnRefId>{txn_ref_id}</txnRefId>"
        xml_request += f"<complaintType>{complaint_type}</complaintType>"
        xml_request += f"<complaintDesc>{complaint_desc}</complaintDesc>"
        xml_request += f"<participantType>{participant_type}</participantType>"
        xml_request += f"<participantId>{participant_id}</participantId>"
        if complaint_disposition:
            xml_request += f"<complaintDisposition>{complaint_disposition}</complaintDisposition>"
        if service_reason:
            xml_request += f"<serviceReason>{service_reason}</serviceReason>"
        xml_request += "</complaintRegistration>"

        return await self.send_request("extComplaints/register", xml_request)

    async def track_complaint(self, complaint_id: str) -> str:
        """
        Track complaint status with BBPS.

        Args:
            complaint_id: The complaint ID to track

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?>'
        xml_request += "<complaintTracking>"
        xml_request += f"<complaintId>{complaint_id}</complaintId>"
        xml_request += "</complaintTracking>"

        return await self.send_request("extComplaints/track", xml_request)

    async def validate_biller(
        self,
        agent_id: str,
        agent_device_info: dict,
        customer_info: dict,
        biller_id: str,
        input_params: dict,
    ) -> str:
        """
        Validate biller information with BBPS API.

        Args:
            agent_id: Agent ID
            agent_device_info: Device information
            customer_info: Customer information
            biller_id: Biller ID to validate
            input_params: Input parameters for validation

        Returns:
            XML response string
        """
        xml_request = self._build_biller_validation_xml(
            agent_id, agent_device_info, customer_info, biller_id, input_params
        )
        return await self.send_request("extBillValCntrl/billValidationRequest", xml_request)

    async def get_plan_details(
        self,
        biller_id: str,
        plan_type: Optional[str] = None,
    ) -> str:
        """
        Get plan details from BBPS API (Plan Pull API).

        Args:
            biller_id: Biller ID to get plans for
            plan_type: Optional plan type filter

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?>'
        xml_request += "<planMdmRequest>"
        xml_request += f"<billerId>{biller_id}</billerId>"
        if plan_type:
            xml_request += f"<planType>{plan_type}</planType>"
        xml_request += "</planMdmRequest>"

        return await self.send_request("extPlanMDM/planMdmRequest", xml_request)

    async def enquire_deposit(
        self,
        from_date: str,
        to_date: str,
    ) -> str:
        """
        Enquire deposit details from BBPS API.

        Args:
            from_date: Start date in YYYY-MM-DD format
            to_date: End date in YYYY-MM-DD format

        Returns:
            XML response string
        """
        xml_request = '<?xml version="1.0" encoding="UTF-8"?>'
        xml_request += "<depositEnquiry>"
        xml_request += f"<fromDate>{from_date}</fromDate>"
        xml_request += f"<toDate>{to_date}</toDate>"
        xml_request += "</depositEnquiry>"

        return await self.send_request("enquireDeposit/fetchDetails", xml_request)

    # def _build_fetch_bill_xml(
    #     self, agent_id, agent_device_info, customer_info, biller_info, amount
    # ) -> str:
    #     """Build XML request for fetching bill."""
        
    #     print("biller info in xml builder:", biller_info)
        
    #     xml = '<?xml version="1.0" encoding="UTF-8"?>'
    #     xml += "<billFetchRequest>"
    #     xml += "<agentDeviceInfo>"
    #     for key, value in agent_device_info.items():
    #         xml += f"<{key}>{value}</{key}>"
    #     xml += "</agentDeviceInfo>"
    #     xml += f"<agentId>{agent_id}</agentId>"
    #     xml += f"<billerId>{biller_info['billerId']}</billerId>"
    #     xml += "<customerInfo>"
    #     for key, value in customer_info.items():
    #         xml += f"<{key}>{value}</{key}>"
    #     xml += "</customerInfo>"
    #     xml += "<inputParams>"
    #     for key, value in biller_info.items():
    #         xml += f"<{key}>{value}</{key}>"
    #     xml += "</inputParams>"
    #     xml += "</billFetchRequest>"
    #     return xml

    def _build_fetch_bill_xml(
        self, agent_id, agent_device_info, customer_info, biller_id, input_params
    ) -> str:
        """
        Build XML request for fetching bill as per BBPS API documentation.

        XML Format:
        <billFetchRequest>
            <agentDeviceInfo>...</agentDeviceInfo>
            <agentId>...</agentId>
            <billerId>...</billerId>
            <customerInfo>...</customerInfo>
            <inputParams>
                <input>
                    <paramName>...</paramName>
                    <paramValue>...</paramValue>
                </input>
            </inputParams>
        </billFetchRequest>
        """
        xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        xml += "<billFetchRequest>"

        # Agent Device Info
        xml += "<agentDeviceInfo>"
        xml += '''<app>LCRPAY</app>
                <imei>000000000000000</imei>
                <initChannel>MOB</initChannel>
                <ip>160.187.80.173</ip>
                <os>android</os>'''

        # for key, value in agent_device_info.items():
        #     xml += f"<{key}>{value}</{key}>"
        xml += "</agentDeviceInfo>"

        # Agent ID
        xml += f"<agentId>{agent_id}</agentId>"

        # Biller ID
        xml += f"<billerId>{biller_id}</billerId>"

        # Customer Info
        xml += "<customerInfo>"
        for key, value in customer_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</customerInfo>"

        # Input Params - each param as <input><paramName>...</paramName><paramValue>...</paramValue></input>
        xml += "<inputParams>"
        for param_name, param_value in input_params.items():
            xml += "<input>"
            xml += f"<paramName>{param_name}</paramName>"
            xml += f"<paramValue>{param_value}</paramValue>"
            xml += "</input>"
        xml += "</inputParams>"

        xml += "</billFetchRequest>"
        
        print("Built bill fetch XML:", xml)

        logger.debug(f"Built bill fetch XML: {xml}")
        return xml


    


    def _build_pay_bill_xml(
        self, agent_id, agent_device_info, customer_info, biller_info, payment_info
    ) -> str:
        """Build XML request for paying bill."""
        xml = '<?xml version="1.0" encoding="UTF-8"?>'
        xml += "<billPayRequest>"
        xml += f"<agentId>{agent_id}</agentId>"
        xml += "<agentDeviceInfo>"
        for key, value in agent_device_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</agentDeviceInfo>"
        xml += "<customerInfo>"
        for key, value in customer_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</customerInfo>"
        xml += "<billerInfo>"
        for key, value in biller_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</billerInfo>"
        xml += "<paymentInfo>"
        for key, value in payment_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</paymentInfo>"
        xml += "</billPayRequest>"
        return xml

    def _build_biller_validation_xml(
        self, agent_id, agent_device_info, customer_info, biller_id, input_params
    ) -> str:
        """Build XML request for biller validation."""
        xml = '<?xml version="1.0" encoding="UTF-8"?>'
        xml += "<billerValidationRequest>"
        xml += f"<agentId>{agent_id}</agentId>"
        xml += "<agentDeviceInfo>"
        for key, value in agent_device_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</agentDeviceInfo>"
        xml += "<customerInfo>"
        for key, value in customer_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</customerInfo>"
        xml += f"<billerId>{biller_id}</billerId>"
        xml += "<inputParams>"
        for key, value in input_params.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</inputParams>"
        xml += "</billerValidationRequest>"
        return xml


# Singleton instance
async_bbps_api_service = AsyncBBPSAPIService()
