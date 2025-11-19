
# from typing import Dict

# import xml.etree.ElementTree as ET

# import xmltodict
# import os
# import urllib3
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# from dotenv import load_dotenv
# load_dotenv()


# bill_response_xml="""
#     <biller>
#         <billerId>AXIS00000NAT31</billerId>
#         <billerAliasName>Axis Bank FASTag</billerAliasName>
#         <billerName>Axis Bank Fastag</billerName>
#         <billerCategory>Fastag</billerCategory>
#         <billerAdhoc>false</billerAdhoc>
#         <billerCoverage>IND</billerCoverage>
#         <billerFetchRequiremet>MANDATORY</billerFetchRequiremet>
#         <billerPaymentExactness>Exact and above</billerPaymentExactness>
#         <billerSupportBillValidation>NOT_SUPPORTED</billerSupportBillValidation>
#         <supportPendingStatus>No</supportPendingStatus>
#         <supportDeemed>Yes</supportDeemed>
#         <billerStatus>ACTIVE</billerStatus>
#         <billerTimeout></billerTimeout>
#         <billerInputParams>
#             <paramInfo>
#                 <paramName>Vehicle Registration Number / Wallet Number</paramName>
#                 <dataType>ALPHANUMERIC</dataType>
#                 <isOptional>false</isOptional>
#                 <minLength>8</minLength>
#                 <maxLength>20</maxLength>
#                 <visibility>true</visibility>
#             </paramInfo>
#         </billerInputParams>
#         <billerAdditionalInfo>
#             <paramInfo>
#                 <paramName>Maximum Permissible Recharge Amount</paramName>
#             </paramInfo>
#             <paramInfo>
#                 <paramName>Tag Status</paramName>
#             </paramInfo>
#             <paramInfo>
#                 <paramName>Wallet Balance</paramName>
#             </paramInfo>
#         </billerAdditionalInfo>
#         <billerAmountOptions>BASE_BILL_AMOUNT,,,</billerAmountOptions>
#         <billerPaymentModes>
#             <paymentModeInfo>
#                 <paymentMode>Internet Banking</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>Debit Card</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>Credit Card</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>Prepaid Card</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>IMPS</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>UPI</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>Wallet</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>NEFT</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>AEPS</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#             <paymentModeInfo>
#                 <paymentMode>Account Transfer</paymentMode>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentModeInfo>
#         </billerPaymentModes>
#         <billerDescription>Please enter a valid Vehicle Number without spaces (e.g.AB01AB1234) OR Wallet Number. The vehicle number must be tagged to the FASTAG issued by the same bank.</billerDescription>
#         <rechargeAmountInValidationRequest></rechargeAmountInValidationRequest>
#         <billerPaymentChannels>
#             <paymentChannelInfo>
#                 <paymentChannelName>INT</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>INTB</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>MOB</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>MOBB</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>POS</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>MPOS</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>ATM</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>BNKBRNCH</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>KIOSK</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>AGT</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#             <paymentChannelInfo>
#                 <paymentChannelName>BSC</paymentChannelName>
#                 <minAmount>100</minAmount>
#                 <maxAmount>10000000</maxAmount>
#             </paymentChannelInfo>
#         </billerPaymentChannels>
#         <billerAdditionalInfoPayment/>
#         <planAdditionalInfo/>
#         <planMdmRequirement>NOT_SUPPORTED</planMdmRequirement>
#         <billerResponseType>SINGLE</billerResponseType>
#         <billerPlanResponseParams/>
#         <interchangeFeeCCF1>
#             <feeCode>CCF1</feeCode>
#             <feeDirection>C2B</feeDirection>
#             <flatFee>0</flatFee>
#             <percentFee>0.00</percentFee>
#             <feeMinAmt>1</feeMinAmt>
#             <feeMaxAmt>2147483647</feeMaxAmt>
#         </interchangeFeeCCF1>
#     </biller>

# """




# biller_adhoc = ET.fromstring(bill_response_xml).find("billerAdhoc").text
# print("biller adhoc is",biller_adhoc)

# root=ET.fromstring(bill_response_xml)
# print("root is",root)

# biller_response_tree = ET.ElementTree(root)

# print("biller reposnse tree is")

# biller_response = root.find("biller")
# additional_info = root.find("billerAdditionalInfo")


# print("====",biller_response,additional_info)



# # biller_response_tree = ET.ElementTree(biller_response)
# # biller_response_str = ET.tostring(biller_response, encoding='unicode')

# # additional_info_tree = ET.ElementTree(additional_info)
# # additional_info_str = ET.tostring(additional_info, encoding='unicode')


# # print("=====>done")