import pytest

import uetshop_sdk.client as client_module
from uetshop_sdk import APIError, UetShopClient


class FakeResponse:
    def __init__(self, status_code, payload=None, text=""):
        self.status_code = status_code
        self.payload = payload
        self.text = text
        self.ok = status_code < 400

    def json(self):
        if self.payload is None:
            raise ValueError("response has no JSON body")
        return self.payload


class FakeSession:
    def __init__(self, responses):
        self.headers = {}
        self.responses = iter(responses)
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return next(self.responses)


def use_fake_session(monkeypatch, responses):
    session = FakeSession(responses)
    monkeypatch.setattr(client_module.requests, "Session", lambda: session)
    return session


def test_client_validates_key_and_sets_authorization_header(monkeypatch):
    session = use_fake_session(monkeypatch, [])

    with pytest.raises(ValueError):
        UetShopClient("invalid-key")

    client = UetShopClient("sk_test_example", base="http://localhost:5000/")

    assert client.base == "http://localhost:5000"
    assert session.headers["Authorization"] == "Bearer sk_test_example"


def test_pricing_request_returns_data_and_uses_configured_timeout(monkeypatch):
    session = use_fake_session(monkeypatch, [FakeResponse(200, {"v": "test"})])
    client = UetShopClient("sk_test_example", timeout=4)

    assert client.pricing() == {"v": "test"}
    assert session.calls == [
        (
            "GET",
            "http://localhost:5000/api/v1/pricing",
            {"timeout": 4},
        )
    ]


def test_usage_request_sends_customer_and_tier(monkeypatch):
    session = use_fake_session(monkeypatch, [FakeResponse(200, {"calls": 10})])
    client = UetShopClient("sk_test_example")

    assert client.usage("customer-1", "pro") == {"calls": 10}
    assert session.calls[0][1] == (
        "http://localhost:5000/api/v1/usage/customer-1"
    )
    assert session.calls[0][2]["params"] == {"tier": "pro"}


def test_retries_rate_limit_and_server_errors_with_backoff(monkeypatch):
    session = use_fake_session(
        monkeypatch,
        [
            FakeResponse(429),
            FakeResponse(503),
            FakeResponse(200, {"v": "test"}),
        ],
    )
    delays = []
    monkeypatch.setattr(client_module.time, "sleep", delays.append)
    client = UetShopClient("sk_test_example")

    assert client.pricing() == {"v": "test"}
    assert delays == [1, 2]
    assert len(session.calls) == 3


def test_client_does_not_retry_other_client_errors(monkeypatch):
    session = use_fake_session(
        monkeypatch,
        [FakeResponse(400, {"error": {"code": "invalid_tier", "message": "bad"}})],
    )
    client = UetShopClient("sk_test_example")

    with pytest.raises(APIError, match="400 invalid_tier: bad") as exc_info:
        client.pricing()

    assert exc_info.value.code == "invalid_tier"
    assert exc_info.value.status == 400
    assert len(session.calls) == 1


def test_retry_exhaustion_raises_api_error(monkeypatch):
    session = use_fake_session(
        monkeypatch,
        [FakeResponse(503), FakeResponse(503), FakeResponse(503)],
    )
    delays = []
    monkeypatch.setattr(client_module.time, "sleep", delays.append)
    client = UetShopClient("sk_test_example")

    with pytest.raises(APIError, match="503 max_retries: exhausted"):
        client.pricing()

    assert delays == [1, 2]
    assert len(session.calls) == 3
