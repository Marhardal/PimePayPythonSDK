import httpx
import pytest

from primepay.client import Client, Customer, LineItem

from conftest import BASE_URL, SECRET_KEY

V1 = f"{BASE_URL}/v1"


# --- URL building and API version ---------------------------------------------


def test_trailing_slash_on_base_url_is_dropped(client):
    assert client.base_url == BASE_URL


def test_default_api_version_is_v1(client):
    assert client._url("payments/1") == f"{V1}/payments/1"


@pytest.mark.parametrize("version", ["v2", "/v2", "v2/", "/v2/"])
def test_custom_api_version(version):
    c = Client(BASE_URL, SECRET_KEY, api_version=version)
    assert c._url("payments/1") == f"{BASE_URL}/v2/payments/1"


def test_custom_api_version_is_used_for_requests(http):
    Client(BASE_URL, SECRET_KEY, api_version="v2").get_payment("P1")
    assert http.last.url == f"{BASE_URL}/v2/payments/P1"


def test_list_operators_is_unversioned(client, http):
    client.list_operators("MW")
    assert http.last.url == f"{BASE_URL}/mobile-money/operators"
    assert http.last.params == {"country": "MW"}


# --- Request plumbing ------------------------------------------------------------


def test_get_sends_bearer_token(client, http):
    client.get_payment("P1")
    assert http.last.headers["Authorization"] == f"Bearer {SECRET_KEY}"


def test_post_sends_auth_and_given_idempotency_key(client, http):
    client.create_payment_link("Shirt", 100, idempotency_key="idem-1")
    headers = http.last.headers
    assert headers["Authorization"] == f"Bearer {SECRET_KEY}"
    assert headers["Secret-key"] == SECRET_KEY
    assert headers["Idempotency-Key"] == "idem-1"


def test_post_generates_idempotency_key_when_missing(client, http):
    client.create_payment_link("Shirt", 100)
    client.create_payment_link("Shirt", 100)
    first, second = (c.headers["Idempotency-Key"] for c in http.calls)
    assert first and second and first != second


def test_data_envelope_is_unwrapped(client, http):
    http.respond({"data": {"id": "P1"}})
    assert client.get_payment("P1") == {"id": "P1"}


def test_response_without_envelope_is_returned_as_is(client, http):
    http.respond([{"code": "AIRTEL"}])
    assert client.list_operators("MW") == [{"code": "AIRTEL"}]


def test_http_error_is_raised(client, http):
    http.respond({"error": "nope"}, status_code=404)
    with pytest.raises(httpx.HTTPStatusError):
        client.get_payment("missing")


# --- GET endpoints ---------------------------------------------------------------


@pytest.mark.parametrize(
    "method, args, path, params",
    [
        ("get_payment", ("P 1/2",), "payments/P%201%2F2", None),
        ("get_payment_by_order_id", ("ORD-1",), "payments/", {"merchantOrderId": "ORD-1"}),
        ("list_refunds", ("P1",), "payments/P1/refunds", None),
        ("get_refund", ("R1",), "refunds/R1", None),
        ("get_account", ("ACC1",), "transfers/merchant-account/recipient", {"accountCode": "ACC1"}),
        ("get_wallet", ("0991",), "transfers/wallet/recipient", {"phone": "0991"}),
        ("get_transfer", ("T1",), "transfers/T1", None),
        ("get_mobile_money", ("airtel", " 0991 "), "payouts/mobile-money/recipient", {"provider": "airtel", "phone": "0991"}),
        ("get_bank", ("NBM",), "payouts/bank/recipient", {"bankCode": "NBM"}),
        ("get_payout", ("PO1",), "payouts/PO1", None),
        ("get_payment_link", ("L1",), "payment-links/L1", None),
        ("get_checkout", ("S1",), "checkout/sessions/S1", None),
    ],
)
def test_get_endpoints(client, http, method, args, path, params):
    getattr(client, method)(*args)
    assert http.last.method == "GET"
    assert http.last.url == f"{V1}/{path}"
    assert http.last.params == params


def test_get_banks_returns_bank_list(client, http):
    http.respond({"data": {"banks": [{"code": "NBM"}]}})
    assert client.get_banks() == [{"code": "NBM"}]
    assert http.last.url == f"{V1}/payouts/banks"


# --- Payment links ---------------------------------------------------------------


def test_create_payment_link(client, http):
    client.create_payment_link("Shirt", 100, description="Blue", collect_email=True)
    assert http.last.url == f"{V1}/payment-links"
    assert http.last.json == {"name": "Shirt", "amount": 100, "collectEmail": True, "description": "Blue"}


def test_create_sub_merchant_payment_link(client, http):
    client.create_sub_merchant_payment_link(
        "SUB 1", "Shirt", 100, "idem-1",
        items=[LineItem("Shirt", 50, 2)], usage="once", expires_in="1d",
    )
    assert http.last.url == f"{V1}/sub-merchants/SUB%201/payment-links"
    assert http.last.json == {
        "name": "Shirt",
        "amount": 100,
        "collectEmail": False,
        "usage": "once",
        "expiresIn": "1d",
        "items": [{"name": "Shirt", "unitAmount": 50, "quantity": 2}],
    }


@pytest.mark.parametrize("action", ["deactivate", "reactivate"])
def test_toggle_payment_link(client, http, action):
    getattr(client, f"{action}_payment_link")("L1")
    assert http.last.url == f"{V1}/payment-links/L1/{action}"
    assert http.last.json is None


# --- Checkout --------------------------------------------------------------------


def test_create_checkout_session(client, http):
    client.create_checkout_session(
        100, "MWK", "REF1", "Order", "https://r", "https://c", "idem-1",
        customer=Customer(first_name="Ann", email="a@example.test"),
        line_items=[LineItem("Shirt", 50, 2, description="Blue")],
        metadata={"k": "v"},
        sub_merchant_account_code="SUB1",
    )
    assert http.last.url == f"{V1}/checkout/sessions"
    assert http.last.json == {
        "amount": 100,
        "currency": "MWK",
        "reference": "REF1",
        "description": "Order",
        "return_url": "https://r",
        "cancel_url": "https://c",
        "customer": {"first_name": "Ann", "last_name": None, "email": "a@example.test", "phone": None},
        "line_items": [{"name": "Shirt", "description": "Blue", "quantity": 2, "unit_amount": 50}],
        "metadata": {"k": "v"},
        "sub_merchant_account_code": "SUB1",
    }


def test_cancel_checkout_session(client, http):
    client.cancel_checkout_session("S1")
    assert http.last.url == f"{V1}/checkout/sessions/S1/expire"


# --- Payouts and transfers -------------------------------------------------------


def test_pay_bank_account(client, http):
    client.pay_bank_account(100, "MWK", "NBM", "123", "Ann", "REF1", "idem-1", recipient_name="Ann B")
    assert http.last.url == f"{V1}/payouts/bank"
    assert http.last.json == {
        "amount": 100, "currency": "MWK", "bankCode": "NBM", "accountNumber": "123",
        "accountName": "Ann", "reference": "REF1", "recipientName": "Ann B",
    }


def test_pay_mobile_money(client, http):
    client.pay_mobile_money(100, "MWK", "airtel", "0991", "REF1", "idem-1", description="Pay")
    assert http.last.url == f"{V1}/payouts/mobile-money"
    assert http.last.json == {
        "amount": 100, "currency": "MWK", "provider": "airtel", "phone": "0991",
        "reference": "REF1", "description": "Pay",
    }


def test_transfer_to_wallet(client, http):
    client.transfer_to_wallet(100, "MWK", "0991", "idem-1")
    assert http.last.url == f"{V1}/transfers/wallet"
    assert http.last.json == {"amount": 100, "currency": "MWK", "phone": "0991"}


def test_transfer_to_merchant_account(client, http):
    client.transfer_to_merchant_account(100, "MWK", "ACC1", "own_account", "idem-1")
    assert http.last.url == f"{V1}/transfers/merchant-account"
    assert http.last.json == {"amount": 100, "currency": "MWK", "accountCode": "ACC1", "recipientType": "own_account"}


# --- Refunds ---------------------------------------------------------------------


def test_partial_refund(client, http):
    client.refund_payment("P1", "idem-1", amount=40, reason="Damaged")
    assert len(http.calls) == 1
    assert http.last.url == f"{V1}/payments/P1/refunds"
    assert http.last.json == {"amount": 40, "reason": "Damaged"}


def test_full_refund_looks_up_refundable_amount(client, http):
    http.respond({"data": {"refundable": 75}})
    client.refund_payment("P1", "idem-1")
    lookup, refund = http.calls
    assert (lookup.method, lookup.url) == ("GET", f"{V1}/payments/P1/refunds")
    assert (refund.method, refund.json) == ("POST", {"amount": 75})


def test_full_refund_with_nothing_left_raises(client, http):
    http.respond({"data": {"refundable": 0}})
    with pytest.raises(ValueError, match="nothing left to refund"):
        client.refund_payment("P1", "idem-1")
    assert all(c.method == "GET" for c in http.calls)


# --- Mobile money payments -------------------------------------------------------


def test_create_payment(client, http):
    client.create_payment(100, "MWK", "0991", "airtel", "ORD-1", "idem-1", email="a@example.test", metadata={"k": "v"})
    assert http.last.url == f"{V1}/payments/mobile-money"
    assert http.last.json == {
        "amount": 100, "currency": "MWK", "customerPhone": "0991", "provider": "airtel",
        "merchantOrderId": "ORD-1", "email": "a@example.test", "metadata": {"k": "v"},
    }


def test_create_sub_merchant_payment(client, http):
    client.create_sub_merchant_payment("SUB1", 100, "MWK", "0991", "airtel", "ORD-1", "idem-1")
    assert http.last.url == f"{V1}/sub-merchants/SUB1/payments/mobile-money"
    assert http.last.json["merchantOrderId"] == "ORD-1"


# --- Required-argument checks (nothing is sent) ----------------------------------


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.create_sub_merchant_payment_link("", "n", 1, "idem"),
        lambda c: c.create_sub_merchant_payment_link("SUB", "n", 1, ""),
        lambda c: c.deactivate_payment_link(""),
        lambda c: c.reactivate_payment_link(""),
        lambda c: c.create_checkout_session(1, "MWK", "r", "d", "u", "u", ""),
        lambda c: c.cancel_checkout_session(""),
        lambda c: c.pay_bank_account(1, "MWK", "b", "a", "n", "r", ""),
        lambda c: c.pay_mobile_money(1, "MWK", "p", "0991", "r", ""),
        lambda c: c.transfer_to_wallet(1, "MWK", "0991", ""),
        lambda c: c.transfer_to_merchant_account(1, "MWK", "A", "own_account", ""),
        lambda c: c.refund_payment("", "idem"),
        lambda c: c.refund_payment("P1", ""),
        lambda c: c.create_payment(1, "MWK", "0991", "p", "o", ""),
        lambda c: c.create_sub_merchant_payment("", 1, "MWK", "0991", "p", "o", "idem"),
        lambda c: c.create_sub_merchant_payment("SUB", 1, "MWK", "0991", "p", "o", ""),
    ],
)
def test_missing_required_values_raise_before_sending(client, http, call):
    with pytest.raises(ValueError):
        call(client)
    assert http.calls == []
