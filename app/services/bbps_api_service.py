"""BBPS API integration service."""

import logging
import os
from datetime import datetime
from typing import Optional
import requests
import xml.etree.ElementTree as ET

from app.utils.utils import CCAvenueEncryptDecrypt, generate_request_id
from app.core.settings import settings
from app.exceptions import BBPSException

logger = logging.getLogger(__name__)


class BBPSAPIService:
    """Service for interacting with BBPS API."""

    def __init__(self):
        self.base_url = settings.BBPS_BASE_URL
        self.access_code = settings.ACCESS_CODE
        self.institute_id = settings.INSTITUTE_ID
        self.version = settings.VERSION
        self.encryptor = CCAvenueEncryptDecrypt()

    def send_request(self, xml_request: str, save_response: bool = False) -> Optional[str]:
        """
        Encrypt and send request to BBPS API.

        Args:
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

            # Build URL
            url = (
                f"{self.base_url}/extMdmCntrl/mdmRequestNew/xml?"
                f"accessCode={self.access_code}&requestId={request_id}"
                f"&ver={self.version}&instituteId={self.institute_id}"
            )

            headers = {"Content-Type": "application/xml"}

            logger.info(f"Sending BBPS request with ID: {request_id}")

            # Send request
            response = requests.post(
                url,
                data=encrypted_request,
                headers=headers,
                verify=False,  # TODO: Enable SSL verification in production
                timeout=30,
            )

            if response.status_code != 200:
                logger.error(f"BBPS API returned status code: {response.status_code}")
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
                self._save_response(decrypted_response)

            logger.info(f"BBPS request {request_id} completed successfully")
            return decrypted_response

        except requests.RequestException as e:
            logger.error(f"Network error during BBPS request: {e}", exc_info=True)
            raise BBPSException(
                message="Network error communicating with BBPS API",
                status_code=500,
            )
        except Exception as e:
            logger.error(f"Unexpected error during BBPS request: {e}", exc_info=True)
            raise BBPSException(
                message=f"Error communicating with BBPS API: {str(e)}",
                status_code=500,
            )

    def _save_response(self, response: str) -> None:
        """Save BBPS response to file."""
        try:
            file_name = f"bbps_response_{datetime.now().strftime('%Y%m%d%H%M%S')}.xml"
            with open(file_name, "w", encoding="utf-8") as file:
                file.write(response)
            logger.info(f"BBPS response saved to {file_name}")
        except Exception as e:
            logger.warning(f"Failed to save BBPS response to file: {e}")

    def get_biller_mdm(self, biller_ids: list[str]) -> str:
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

        return self.send_request(xml_request)

    def fetch_bill(
        self,
        agent_id: str,
        agent_device_info: dict,
        customer_info: dict,
        biller_info: dict,
        amount: Optional[str] = None,
    ) -> str:
        """
        Fetch bill from BBPS API.

        Args:
            agent_id: Agent ID
            agent_device_info: Device information
            customer_info: Customer information
            biller_info: Biller information
            amount: Bill amount (optional)

        Returns:
            XML response string
        """
        xml_request = self._build_fetch_bill_xml(
            agent_id, agent_device_info, customer_info, biller_info, amount
        )
        return self.send_request(xml_request, save_response=True)

    def pay_bill(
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
        return self.send_request(xml_request, save_response=True)

    def _build_fetch_bill_xml(
        self, agent_id, agent_device_info, customer_info, biller_info, amount
    ) -> str:
        """Build XML request for fetching bill."""
        # This is a simplified version - you'll need to adapt based on your actual XML structure
        xml = '<?xml version="1.0" encoding="UTF-8"?>'
        xml += "<billFetchRequest>"
        xml += f"<agentId>{agent_id}</agentId>"
        xml += f"<agentDeviceInfo>{agent_device_info}</agentDeviceInfo>"
        xml += "<customerInfo>"
        for key, value in customer_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</customerInfo>"
        xml += "<billerInfo>"
        for key, value in biller_info.items():
            xml += f"<{key}>{value}</{key}>"
        xml += "</billerInfo>"
        if amount:
            xml += f"<amount>{amount}</amount>"
        xml += "</billFetchRequest>"
        return xml

    def _build_pay_bill_xml(
        self, agent_id, agent_device_info, customer_info, biller_info, payment_info
    ) -> str:
        """Build XML request for paying bill."""
        # This is a simplified version - you'll need to adapt based on your actual XML structure
        xml = '<?xml version="1.0" encoding="UTF-8"?>'
        xml += "<billPayRequest>"
        xml += f"<agentId>{agent_id}</agentId>"
        xml += f"<agentDeviceInfo>{agent_device_info}</agentDeviceInfo>"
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


# Singleton instance
bbps_api_service = BBPSAPIService()
