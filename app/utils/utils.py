import datetime
# import uuid
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import MD5
import datetime
import uuid

from binascii import hexlify,unhexlify
from hashlib import md5

import xml.etree.ElementTree as ET
import os

from dotenv import load_dotenv

load_dotenv()

def parse_xml(decrypted_text):
    try:
        root = ET.fromstring(decrypted_text)
        return root  # Returns the root XML element
    except ET.ParseError as e:
        print("XML Parsing Error:", str(e))
        return None



def get_julian_date() -> str:
    """
    Converts a given datetime into a custom Julian-like format.
    Format: "ddMYYhhmm"
    """
    
    date=datetime.datetime.now()
    _day = date.strftime("%d")  # Get day (2 digits)
    month = date.month % 10  # Get last digit of the month
    year = date.year % 10  # Get last digit of the year
    hh = date.strftime("%I")  # 12-hour format
    minute = date.strftime("%M")  # Get minute (2 digits)

    julian_day = f"{_day}{month}{year}{hh}{minute}"
    return julian_day

# Function to generate a unique request ID
def generate_request_id():
    return str(uuid.uuid4()).replace("-", "A")[:27] + get_julian_date()



class CCAvenueEncryptDecrypt:
    """Class for encrypting and decrypting XML data using AES with CBC mode."""

    def __init__(self) -> None:
        """Initialize with AES key and IV."""
        self.__IV = b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
        # self.__KEY = "761A4AC1DC4226818FE3BC41D5860049"
        self.__KEY = os.getenv("CCA_ENCRYPTION_KEY")

    def getkey(self):
        """Return the working key used for encryption and decryption."""
        return self.__KEY
    def pad(self, data):
        """Pad XML input data to a multiple of the AES block size (16 bytes)."""
        length = 16 - (len(data) % 16)
        data += chr(length) * length
        return data.encode("utf-8")
    def enc_dec_cipher(self):
        """Return an AES cipher object configured for encryption and decryption."""
        key_hash = MD5.new(self.__KEY.encode("utf-8")).digest()
        return AES.new(key_hash, AES.MODE_CBC, self.__IV)

    def encrypt(self, xml_data: str) -> str:
        """Encrypt XML data with PKCS7 padding."""
        cipher = self.enc_dec_cipher()
        padded_xml = pad(xml_data.encode("utf-8"), AES.block_size)  # Ensure proper padding
        encrypted_bytes = cipher.encrypt(padded_xml)
        return hexlify(encrypted_bytes).decode("utf-8")



    def decrypt(self, cipherText: str) -> str:
        """Decrypt the given ciphertext and return the original XML."""
        dec_cipher = self.enc_dec_cipher()
        decrypted_bytes = dec_cipher.decrypt(unhexlify(cipherText))
        unpadded_text = unpad(decrypted_bytes, AES.block_size)  # Ensure correct unpadding
        return unpadded_text.decode("utf-8")


class NCCAvenueEncryptDecrypt:
    """Class for encrypting and decrypting XML data using AES with CBC mode."""

    def __init__(self) -> None:
        """Initialize with AES key and IV."""
        self.__IV = b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
        self.__KEY = os.getenv("CCA_ENCRYPTION_KEY")

    def enc_dec_cipher(self):
        """Return an AES cipher object configured for encryption and decryption."""
        key_hash = MD5.new(self.__KEY.encode("utf-8")).digest()
        return AES.new(key_hash, AES.MODE_CBC, self.__IV)

    def encrypt(self, xml_data: str) -> str:
        """Encrypt XML data with PKCS7 padding."""
        cipher = self.enc_dec_cipher()
        padded_xml = pad(xml_data.encode("utf-8"), AES.block_size)  # Ensure proper padding
        encrypted_bytes = cipher.encrypt(padded_xml)
        return hexlify(encrypted_bytes).decode("utf-8")

    def decrypt(self, cipherText: str) -> str:
        """Decrypt the given ciphertext and return the original XML."""
        dec_cipher = self.enc_dec_cipher()
        decrypted_bytes = dec_cipher.decrypt(unhexlify(cipherText))
        unpadded_text = unpad(decrypted_bytes, AES.block_size)  # Ensure correct unpadding
        return unpadded_text.decode("utf-8")


def xml_to_dict(element):
    data = {}
    
    for child in element:
        # If child has sub-elements, process recursively
        child_data = xml_to_dict(child) if len(child) > 0 else (child.text.strip() if child.text else None)

        # Handle multiple elements with the same tag as a list
        if child.tag in data:
            if not isinstance(data[child.tag], list):
                data[child.tag] = [data[child.tag]]  # Convert existing entry into a list
            data[child.tag].append(child_data)  # Append new item to the list
        else:
            data[child.tag] = child_data

    return data