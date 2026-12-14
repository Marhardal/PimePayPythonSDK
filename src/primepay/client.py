from dataclasses import dataclass
from typing import Literal
from urllib.parse import quote
import uuid

import httpx


@dataclass
class LineItem:
    name: str
    unit_amount: float
    quantity: int
    description: str | None = None


@dataclass
class Customer:
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    phone: str | None = None


class Client:
    def __init__(self, base_url: str, secret_key: str, api_version: str = "v1"):
        self.base_url = base_url.rstrip("/")
        self.api_version = api_version.strip("/")
        self._secret_key = secret_key

    def _url(self, path: str, versioned: bool = True) -> str:
        if versioned:
            return f"{self.base_url}/{self.api_version}/{path}"
        return f"{self.base_url}/{path}"

    def _get(self, path: str, params: dict | None = None, versioned: bool = True):
        url = self._url(path, versioned)
        headers = {"Authorization": f"Bearer {self._secret_key}"}

        response = httpx.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()

        body = response.json()

        if isinstance(body, dict) and "data" in body:
            return body["data"]

        return body

    def _post(self, path: str, body: dict | None = None, idempotency_key: str | None = None):
        url = self._url(path)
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
        return self._get("mobile-money/operators", params={"country": country}, versioned=False)

    def get_payment(self, reference: str) -> dict:
        return self._get(f"payments/{quote(reference, safe='')}")

    def get_payment_by_order_id(self, order_id: str) -> dict:
        return self._get("payments/", params={"merchantOrderId": order_id})

    def list_refunds(self, reference: str) -> dict:
        return self._get(f"payments/{quote(reference, safe='')}/refunds")

    def get_refund(self, reference: str) -> dict:
        return self._get(f"refunds/{quote(reference, safe='')}")

    def get_account(self, account_code: str) -> dict:
        return self._get("transfers/merchant-account/recipient", params={"accountCode": account_code})

    def get_wallet(self, phone: str) -> dict:
        return self._get("transfers/wallet/recipient", params={"phone": phone})

    def get_transfer(self, reference: str) -> dict:
        return self._get(f"transfers/{quote(reference, safe='')}")

    def get_mobile_money(self, provider: str, phone: str) -> dict:
        return self._get("payouts/mobile-money/recipient", params={"provider": provider, "phone": phone.strip()})

    def get_bank(self, bank_code: str) -> dict:
        return self._get("payouts/bank/recipient", params={"bankCode": bank_code})

    def get_banks(self) -> list[dict]:
        return self._get("payouts/banks")["banks"]

    def get_payout(self, reference: str) -> dict:
        return self._get(f"payouts/{quote(reference, safe='')}")

    def get_payment_link(self, reference: str) -> dict:
        return self._get(f"payment-links/{quote(reference, safe='')}")

    def get_checkout(self, session_id: str) -> dict:
        return self._get(f"checkout/sessions/{quote(session_id, safe='')}")
    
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

        return self._post("payment-links", body, idempotency_key)

    def create_sub_merchant_payment_link(
        self,
        sub_merchant_code: str,
        name: str,
        amount: float,
        idempotency_key: str,
        description: str | None = None,
        items: list[LineItem] | None = None,
        usage: Literal["once", "many"] | None = None,
        expires_in: str | None = None,
        collect_email: bool = False,
    ) -> dict:
        if not sub_merchant_code:
            raise ValueError("sub_merchant_code is required.")
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {"name": name, "amount": amount, "collectEmail": collect_email}

        if description is not None:
            body["description"] = description
        if usage is not None:
            body["usage"] = usage
        if expires_in is not None:
            body["expiresIn"] = expires_in
        if items is not None:
            body["items"] = [
                {"name": item.name, "unitAmount": item.unit_amount, "quantity": item.quantity}
                for item in items
            ]

        path = f"sub-merchants/{quote(sub_merchant_code, safe='')}/payment-links"
        return self._post(path, body, idempotency_key)
    
    def deactivate_payment_link(self, link_id: str, idempotency_key: str | None = None) -> dict:
        if not link_id:
            raise ValueError("link_id is required.")

        return self._post(f"payment-links/{quote(link_id, safe='')}/deactivate", None, idempotency_key)

    def reactivate_payment_link(self, link_id: str, idempotency_key: str | None = None) -> dict:
        if not link_id:
            raise ValueError("link_id is required.")

        return self._post(f"payment-links/{quote(link_id, safe='')}/reactivate", None, idempotency_key)

    def create_checkout_session(
        self,
        amount: float,
        currency: str,
        reference: str,
        description: str,
        return_url: str,
        cancel_url: str,
        idempotency_key: str,
        customer: Customer | None = None,
        line_items: list[LineItem] | None = None,
        metadata: dict[str, str] | None = None,
        sub_merchant_account_code: str | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {
            "amount": amount,
            "currency": currency,
            "reference": reference,
            "description": description,
            "return_url": return_url,
            "cancel_url": cancel_url,
        }

        if customer is not None:
            body["customer"] = {
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "email": customer.email,
                "phone": customer.phone,
            }

        if line_items is not None:
            body["line_items"] = [
                {
                    "name": item.name,
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit_amount": item.unit_amount,
                }
                for item in line_items
            ]

        if metadata is not None:
            body["metadata"] = metadata

        if sub_merchant_account_code is not None:
            body["sub_merchant_account_code"] = sub_merchant_account_code

        return self._post("checkout/sessions", body, idempotency_key)
    
    def cancel_checkout_session(self, session_id: str, idempotency_key: str | None = None) -> dict:
        if not session_id:
            raise ValueError("session_id is required.")

        return self._post(f"checkout/sessions/{quote(session_id, safe='')}/expire", None, idempotency_key)

    def pay_bank_account(
        self,
        amount: float,
        currency: str,
        bank_code: str,
        account_number: str,
        account_name: str,
        reference: str,
        idempotency_key: str,
        recipient_name: str | None = None,
        description: str | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {
            "amount": amount,
            "currency": currency,
            "bankCode": bank_code,
            "accountNumber": account_number,
            "accountName": account_name,
            "reference": reference,
        }

        if recipient_name is not None:
            body["recipientName"] = recipient_name
        if description is not None:
            body["description"] = description

        return self._post("payouts/bank", body, idempotency_key)

    def pay_mobile_money(
        self,
        amount: float,
        currency: str,
        provider: str,
        phone: str,
        reference: str,
        idempotency_key: str,
        recipient_name: str | None = None,
        description: str | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {
            "amount": amount,
            "currency": currency,
            "provider": provider,
            "phone": phone,
            "reference": reference,
        }

        if recipient_name is not None:
            body["recipientName"] = recipient_name
        if description is not None:
            body["description"] = description

        return self._post("payouts/mobile-money", body, idempotency_key)

    def transfer_to_wallet(
        self,
        amount: float,
        currency: str,
        phone: str,
        idempotency_key: str,
        description: str | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {"amount": amount, "currency": currency, "phone": phone}

        if description is not None:
            body["description"] = description

        return self._post("transfers/wallet", body, idempotency_key)

    def transfer_to_merchant_account(
        self,
        amount: float,
        currency: str,
        account_code: str,
        recipient_type: Literal["own_account", "other_account"],
        idempotency_key: str,
        description: str | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = {
            "amount": amount,
            "currency": currency,
            "accountCode": account_code,
            "recipientType": recipient_type,
        }

        if description is not None:
            body["description"] = description

        return self._post("transfers/merchant-account", body, idempotency_key)

    def refund_payment(
        self,
        reference: str,
        idempotency_key: str,
        amount: float | None = None,
        reason: str | None = None,
    ) -> dict:
        if not reference:
            raise ValueError("reference is required.")
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        # No amount means a full refund. PrimePay needs an amount, so look up what is left.
        if amount is None:
            amount = self.list_refunds(reference)["refundable"]
            if amount <= 0:
                raise ValueError(f"Payment {reference} has nothing left to refund.")

        body = {"amount": amount}

        if reason is not None:
            body["reason"] = reason

        return self._post(f"payments/{quote(reference, safe='')}/refunds", body, idempotency_key)

    def create_payment(
        self,
        amount: float,
        currency: str,
        customer_phone: str,
        provider: str,
        merchant_order_id: str,
        idempotency_key: str,
        description: str | None = None,
        email: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        callback_url: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict:
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = self._payment_body(
            amount, currency, customer_phone, provider, merchant_order_id,
            description, email, first_name, last_name, callback_url, metadata,
        )
        return self._post("payments/mobile-money", body, idempotency_key)

    def create_sub_merchant_payment(
        self,
        sub_merchant_code: str,
        amount: float,
        currency: str,
        customer_phone: str,
        provider: str,
        merchant_order_id: str,
        idempotency_key: str,
        description: str | None = None,
        email: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        callback_url: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict:
        if not sub_merchant_code:
            raise ValueError("sub_merchant_code is required.")
        if not idempotency_key:
            raise ValueError("idempotency_key is required.")

        body = self._payment_body(
            amount, currency, customer_phone, provider, merchant_order_id,
            description, email, first_name, last_name, callback_url, metadata,
        )
        path = f"sub-merchants/{quote(sub_merchant_code, safe='')}/payments/mobile-money"
        return self._post(path, body, idempotency_key)

    def _payment_body(
        self,
        amount: float,
        currency: str,
        customer_phone: str,
        provider: str,
        merchant_order_id: str,
        description: str | None,
        email: str | None,
        first_name: str | None,
        last_name: str | None,
        callback_url: str | None,
        metadata: dict[str, str] | None,
    ) -> dict:
        body = {
            "amount": amount,
            "currency": currency,
            "customerPhone": customer_phone,
            "provider": provider,
            "merchantOrderId": merchant_order_id,
        }

        optional = {
            "description": description,
            "email": email,
            "firstName": first_name,
            "lastName": last_name,
            "callbackUrl": callback_url,
            "metadata": metadata,
        }
        for key, value in optional.items():
            if value is not None:
                body[key] = value

        return body
