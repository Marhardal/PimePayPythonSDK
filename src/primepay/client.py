import httpx
from urllib.parse import quote

class Client:
    def __init__(self, base_url: str, secret_key: str):
        self.base_url = base_url.rstrip("/")
        self._secret_key = secret_key
      
    def _get(self, path: str, params: dict | None = None):
        url = f"{self.base_url}/{path}"
        headers = {"Authorization": f"Bearer {self._secret_key}"}

        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()

        body = response.json()

        if isinstance(body, dict) and "data" in body:
            return body["data"]

        return body

    def list_operators(self, country: str) -> list[dict]:
        return self._get("mobile-money/operators", params={"country": country})

    def get_payment(self, reference: str) -> dict:
        return self._get(f"v1/payments/{quote(reference, safe='')}")
      
    def get_paymentbyorderID(self, orderId: str) -> dict:
        return self._get(f"v1/payments/", params={"merchantOrderId": orderId})
   
    # 
    def list_refunds(self, reference: str) -> list[dict]:
        return self._get(f"v1/payments/{quote(reference)}/refunds") 
    
    def get_refund(self, reference: str) -> dict:
        return self._get(f"v1/refunds/{quote(reference)}/")
    
    def get_account(self, accountCode: str) -> dict:
        return self._get(f"v1/transfers/merchant-account/recipient", params={"accountCode": quote(accountCode, safe='')})
    
    def get_wallet(self, phone: str) -> dict:
        return self._get(f"v1/transfers/wallet/recipient", params={"phone": quote(phone)})
    
    def get_transfer(self, reference: str) -> dict:
        return self._get(f"v1/transfers/{quote(reference)}")
    
    def get_mobileMoney(self, provider: str, phone: str) -> dict:
        return self._get(f"v1/payouts/mobile-money/recipient", params={"provider": quote(provider, safe=''), "phone": quote(phone, safe='')})
    
    def get_bank(self, bankCode: str) -> dict:
        return self._get(f"v1/payouts/bank/recipient", params={"bankCode": bankCode})
    
    def get_banks(self) ->list[dict]:
        return self._get(f"v1/payouts/banks")["banks"]
    
    def get_payout(self, reference: str) -> dict:
        return self._get(f"v1/payouts/{quote(reference, safe='')}")
    
    def get_paymentlink(self, reference: str) -> dict:
        return self._get(f"v1/payment-links/{quote(reference, safe='')}")
    
    def get_checkout(self, id: str) -> dict:
        return self._get(f"v1/checkout/sessions/{quote(id, safe='')}")