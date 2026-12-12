import os

from dotenv import load_dotenv

from primepay.client import Client

load_dotenv()

client = Client(
    base_url=os.environ["PRIMEPAY_BASE_URL"],
    secret_key=os.environ["PRIMEPAY_SECRET_KEY"],
)

# operators = client.list_operators("MW")

# for operator in operators:
#     print(operator)
    
# payment = client.get_payment("TXN-H35VB5HTEHYK")
# print(payment)

# payment_by_order_id = client.get_payment_by_order_id("1")
# print(payment_by_order_id)

# refund_summary = client.list_refunds("TXN-DVYNF537W445")
# print("Still refundable:", refund_summary["refundable"])
# for refund in refund_summary["refunds"]:
#     print(refund)
    
# refund = client.get_refund("RFD-f46bb0cfce294e6fbafc93d2feea45e7")
# print(refund)

# wallet = client.get_wallet("+265998784631")
# print(wallet)

# # TODO: use a real transfer reference; PrimePay has no transfer TXN-Z27PTSCFFTCW (404)
# # transfer = client.get_transfer("TXN-Z27PTSCFFTCW")
# # print(transfer)

# mobile_money = client.get_mobile_money("TNM", "+265 882 99 74 45")
# print(mobile_money)

# banks = client.get_banks()
# for bank in banks:
#     print(bank)
    
# payout = client.get_payout("PO-8c2fa8d322364e02b392197dfb5846f5")
# print(payout)

# checkout = client.get_checkout("e275a119-5879-47fc-a7b4-aa1dd41799f0")
# print(checkout)

# link = client.create_payment_link(
#     name="SDK test - do not pay",
#     amount=100,
#     description="Testing the Python SDK",
#     idempotency_key="python-sdk-test-link-1",
# )
# print(link)

# deactivate = client.deactivate_payment_link("7e91ecfc-494c-4e75-afa1-c5b7a11203a7")
# print(deactivate)

# reactivate = client.reactivate_payment_link("7e91ecfc-494c-4e75-afa1-c5b7a11203a7")
# print(reactivate)

# create_checkout_session = client.create_checkout_session(
#     1000,
#     "MWK",
#     "m12334567890",
#     "Na",
#     "https://docs.astral.sh/uv/",
#     "https://docs.astral.sh/uv/",
#     "m12334567890"
# )
# print(create_checkout_session)

# cancel_checkout = client.cancel_checkout_session("4cd66c5e-a1a3-4530-96ad-7937e195ec00")
# print(cancel_checkout)

# pay_mobile = client.pay_mobile_money(1000, "MWK", "Airtel", "0998784631", "0998784631", "0998784631")
# print(pay_mobile)

# Calls below move or request REAL money. Uncomment one at a time, with a new idempotency key each time.

# transfer = client.transfer_to_wallet(1000, "MWK", "+265998784631", idempotency_key="wallet-transfer-001")
# print(transfer)

# payment = client.create_payment(
#     amount=1000,
#     currency="MWK",
#     customer_phone="+265998784631",
#     provider="d8d0f888-3a99-4f06-9bad-153c6a36e248",  # Airtel's refId from list_operators
#     merchant_order_id="Order-01234",
#     idempotency_key="Order-01234",
# )
# print(payment)