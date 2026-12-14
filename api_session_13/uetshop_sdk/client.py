import time
from typing import Any

import requests


class APIError(Exception):
    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(f"{status} {code}: {message}")
        self.code = code
        self.status = status


class UetShopClient:
    def __init__(
        self,
        api_key: str,
        base: str = "http://localhost:5000",
        retries: int = 3,
        timeout: float = 10,
    ) -> None:
        if not api_key.startswith(("sk_live_", "sk_test_")):
            raise ValueError("key phải bắt đầu bằng sk_test_ hoặc sk_live_")
        if retries < 1:
            raise ValueError("retries phải lớn hơn hoặc bằng 1")
        if timeout <= 0:
            raise ValueError("timeout phải lớn hơn 0")

        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {api_key}"
        self.base = base.rstrip("/")
        self.retries = retries
        self.timeout = timeout

    def pricing(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/pricing")

    def usage(self, cid: str, tier: str = "free") -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/usage/{cid}",
            params={"tier": tier},
        )

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        last_status = 400
        for attempt in range(self.retries):
            response = self.session.request(
                method,
                f"{self.base}{path}",
                timeout=self.timeout,
                **kwargs,
            )
            last_status = response.status_code

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < self.retries - 1:
                    time.sleep(min(2**attempt, 8))
                    continue
                break

            if response.ok:
                payload = response.json()
                if isinstance(payload, dict):
                    return payload
                raise APIError(
                    "invalid_response",
                    "expected a JSON object",
                    response.status_code,
                )

            try:
                payload = response.json()
            except ValueError:
                payload = {}
            error = payload.get("error", {}) if isinstance(payload, dict) else {}
            if isinstance(error, dict):
                code = error.get("code", "?")
                message = error.get("message", response.text)
            else:
                code = error or "?"
                message = response.text
            raise APIError(str(code), str(message), response.status_code)

        raise APIError("max_retries", "exhausted", last_status)
