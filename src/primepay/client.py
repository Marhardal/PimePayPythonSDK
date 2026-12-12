from urllib.parse import quote
import uuid

import httpx


class Client:
    def __init__(self, base_url: str, secret_key: str):
        self.base_url = base_url.rstrip("/")
        self._secret_key = secret_key

    def _get(self, path: str, params: dict | None = None):
        url = f"{self.base_url}/{path}"
        headers = {"Authorization": f"Bearer {self._secret_key}"}

        response = httpx.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()

        body = response.json()

        if isinstance(body, dict) and "data" in body:
            return body["data"]

        return body

    def _post(self, path: str, body: dict | None = None, idempotency_key: str | None = None):
        url = f"{self.base_url}/{path}"
        headers = {
            "Authorization": f"Bearer {self._secret_key}",
            "Secret-key": self._secret_key,
            "Idempotency-Key": idempotency_key or str(uuid.uuid4()),
        }

        response = httpx.post(url, json=body, headers=headers, timeout=30)
        response.raise_for_status()

        result = response.json()

        if isinstance(result, dict) and "data" in result:
            return result["data"]

        return result

    def list_operators(self, country: str) -> list[dict]:
        return self._get("mobile-money/operators", params={"country": country})

    def get_payment(self, reference: str) -> dict:
        return self._get(f"v1/payments/{quote(reference, safe='')}")

    def get_payment_by_order_id(self, order_id: str) -> dict:
        return self._get("v1/payments/", params={"merchantOrderId": order_id})

    def list_refunds(self, reference: str) -> dict:
        return self._get(f"v1/payments/{quote(reference, safe='')}/refunds")

    def get_refund(self, reference: str) -> dict:
        return self._get(f"v1/refunds/{quote(reference, safe='')}")

    def get_account(self, account_code: str) -> dict:
        return self._get("v1/transfers/merchant-account/recipient", params={"accountCode": account_code})

    def get_wallet(self, phone: str) -> dict:
        return self._get("v1/transfers/wallet/recipient", params={"phone": phone})

    def get_transfer(self, reference: str) -> dict:
        return self._get(f"v1/transfers/{quote(reference, safe='')}")

    def get_mobile_money(self, provider: str, phone: str) -> dict:
        return self._get("v1/payouts/mobile-money/recipient", params={"provider": provider, "phone": phone.strip()})

    def get_bank(self, bank_code: str) -> dict:
        return self._get("v1/payouts/bank/recipient", params={"bankCode": bank_code})

    def get_banks(self) -> list[dict]:
        return self._get("v1/payouts/banks")["banks"]

    def get_payout(self, reference: str) -> dict:
        return self._get(f"v1/payouts/{quote(reference, safe='')}")

    def get_payment_link(self, reference: str) -> dict:
        return self._get(f"v1/payment-links/{quote(reference, safe='')}")

    def get_checkout(self, session_id: str) -> dict:
        return self._get(f"v1/checkout/sessions/{quote(session_id, safe='')}")
    
    def create_payment_link(
        self,
        name: str,
        amount: float,
        description: str | None = None,
        collect_email: bool = False,
        idempotency_key: str | None = None,
    ) -> dict:
        body = {"name": name, "amount": amount, "collectEmail": collect_email}

        if description is not None:
            body["description"] = description

        return self._post("v1/payment-links", body, idempotency_key)
    
    def deactivate_payment_link(
        self,
        id: str,
        idempotency_key: str | None = None
    ) -> dict:
        if id is None:
            raise "Id is required."
        
        return self._post(f"v1/payment-links/{quote(id, safe='')}/deactivate", None, idempotency_key)