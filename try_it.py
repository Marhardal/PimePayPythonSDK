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