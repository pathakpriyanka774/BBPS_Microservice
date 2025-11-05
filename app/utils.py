# import base64
# import binascii
import datetime
# import uuid
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import MD5
import datetime
import uuid

# import requests


from binascii import unhexlify
# from Crypto.Cipher import AES
from binascii import hexlify
from hashlib import md5
# import json
# import zlib
# class EncryptionBBPS:
#     BLOCK_SIZE = 16  # AES block size (128-bit)
#     ENCRYPTION_KEY = "761A4AC1DC4226818FE3BC41D5860049"
#     SALT = bytes([0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 
#                   0x08, 0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f])  # Same salt as .NET code

#     @staticmethod
#     def derive_key_and_iv():
#         """ Derives AES key and IV using PBKDF2, as in the .NET code """
#         key_iv = PBKDF2(EncryptionBBPS.ENCRYPTION_KEY, EncryptionBBPS.SALT, dkLen=48, count=1000)
#         key = key_iv[:32]  # First 32 bytes are the AES key (AES-256)
#         iv = key_iv[32:48]  # Last 16 bytes are the IV
#         return key, iv

#     @staticmethod
#     def encrypt_string_bbps(plain_text):
#         """ Encrypts a string using AES-256-CBC """
#         key, iv = EncryptionBBPS.derive_key_and_iv()
#         cipher = AES.new(key, AES.MODE_CBC, iv)
#         padded_data = pad(plain_text.encode('utf-8'), EncryptionBBPS.BLOCK_SIZE)
#         encrypted_bytes = cipher.encrypt(padded_data)
#         return base64.b64encode(encrypted_bytes).decode('utf-8')

    

    
#     @staticmethod
#     def decrypt_string_bbps(encrypted_text):
#         """ Decrypts a string using AES-256-CBC and ensures proper encoding handling """
#         try:
#             key, iv = EncryptionBBPS.derive_key_and_iv()

#             # Step 1: Detect encoding (Hex or Base64)
#             if all(c in "0123456789abcdefABCDEF" for c in encrypted_text):
#                 encrypted_bytes = binascii.unhexlify(encrypted_text)  # Decode from Hex
#             else:
#                 encrypted_bytes = base64.b64decode(encrypted_text)  # Decode from Base64

#             cipher = AES.new(key, AES.MODE_CBC, iv)
#             decrypted_bytes = cipher.decrypt(encrypted_bytes)

#             print("Decrypted Raw Bytes (Hex):", decrypted_bytes.hex())
#             print("Decrypted Raw Bytes (Raw String):", decrypted_bytes)

#             # Step 2: Try decoding with different encodings
#             encodings = ["utf-8", "utf-16", "latin-1"]
#             for enc in encodings:
#                 try:
#                     decoded_text = decrypted_bytes.decode(enc)
#                     print(f"Decoded Text ({enc}):", decoded_text)
#                     return decoded_text
#                 except UnicodeDecodeError:
#                     print(f"Decoding with {enc} failed. Trying next...")

#             # Step 3: If all encoding attempts fail, return raw hex
#             return f"Failed to decode. Raw output: {decrypted_bytes.hex()}"

#         except Exception as e:
#             return f"General error: {str(e)}"







import xml.etree.ElementTree as ET

def parse_xml(decrypted_text):
    try:
        root = ET.fromstring(decrypted_text)
        return root  # Returns the root XML element
    except ET.ParseError as e:
        print("XML Parsing Error:", str(e))
        return None




class CCAvenueEncryptDecrypt:
    """Class for encrypting and decrypting XML data using AES with CBC mode."""

    def __init__(self) -> None:
        """Initialize the CCAvenueEncryptDecrypt instance with a fixed working key."""
        self.__IV = b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
        self.__KEY = "761A4AC1DC4226818FE3BC41D5860049"  # Example working key

    def getkey(self):
        """Return the working key used for encryption and decryption."""
        return self.__KEY

    def pad(self, data):
        """Pad XML input data to a multiple of the AES block size (16 bytes)."""
        length = 16 - (len(data) % 16)
        data += chr(length) * length
        return data.encode("utf-8")

    def unpad(self, data):
        """Remove padding from decrypted XML data."""
        padding_length = data[-1]
        return data[:-padding_length]

    def enc_dec_cipher(self):
        """Return an AES cipher object configured for encryption and decryption."""
        key_hash = MD5.new(self.__KEY.encode("utf-8")).digest()
        return AES.new(key_hash, AES.MODE_CBC, self.__IV)

    def encrypt(self, xml_data: str) -> str:
        """Encrypt the given XML-formatted data.

        Args:
            xml_data (str): The XML data to be encrypted.

        Returns:
            str: The encrypted ciphertext in hexadecimal format.
        """
        padded_xml = self.pad(xml_data)
        cipher = self.enc_dec_cipher()
        encrypted_bytes = cipher.encrypt(padded_xml)
        return hexlify(encrypted_bytes).decode("utf-8")


    def decrypt(self, cipherText : str):
        """Decrypt the given ciphertext and return the original JSON data.

        Args:
            cipherText (str): The ciphertext to be decrypted, in hexadecimal format.

        Returns:
            dict: The original JSON-formatted data decrypted from the ciphertext.
        """
        dec_cipher = self.enc_dec_cipher()
        decryptedText = dec_cipher.decrypt(unhexlify(cipherText))
        padding_length = decryptedText[-1]
        decryptedText = decryptedText[:-padding_length]
        # print("==========================>")
        return decryptedText.decode('utf-8')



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
