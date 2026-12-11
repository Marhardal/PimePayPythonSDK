import os

from dotenv import load_dotenv

from primepay.client import Client

load_dotenv()

client = Client(
    base_url=os.environ["PRIMEPAY_BASE_URL"],
    secret_key=os.environ["PRIMEPAY_SECRET_KEY"],
)

operators = client.list_operators("MW")

for operator in operators:
    print(operator)
    
payment = client.get_payment("TXN-H35VB5HTEHYK")
print(payment)

paymentbyOrderID = client.get_paymentbyorderID("1")
print(paymentbyOrderID)

# list_refunds = client.list_refunds("RFD-f46bb0cfce294e6fbafc93d2feea45e7")
# for refund in list_refunds:
#     print(refund)
    
refund = client.get_refund("RFD-f46bb0cfce294e6fbafc93d2feea45e7")
print(refund)

# wallet = client.get_wallet("+265882997445")
# print(wallet)

# transfer =client.get_transfer("TXN-Z27PTSCFFTCW")

# mobileMoney = client.get_mobileMoney("TNM", " +265 882 99 74 45")
# print(mobileMoney)

banks = client.get_banks()
for bank in banks:
    print(bank)
    
payout = client.get_payout("PO-8c2fa8d322364e02b392197dfb5846f5")
print(payout)

paymentlink = client.get_paymentlink("2f5d9d42-a5e5-40e1-9e6d-9202861d7d50")
print(paymentlink)

checkout = client.get_checkout("REL-f2d943e40e0d40728ec35039bf458b0d")
print(checkout)

