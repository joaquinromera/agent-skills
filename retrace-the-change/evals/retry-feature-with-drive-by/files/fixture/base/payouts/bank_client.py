"""HTTP client for the partner bank's transfer API."""
import json
import urllib.error
import urllib.request

from payouts.errors import BankError


class BankClient:
    def __init__(self, base_url, timeout_seconds):
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds

    def post_transfer(self, payload):
        """POST one transfer and return the bank's reference, or raise BankError."""
        request = urllib.request.Request(
            f"{self.base_url}/transfers",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                return json.load(response)["reference"]
        except urllib.error.HTTPError as exc:
            raise BankError(exc.code, exc.read().decode(errors="replace")) from exc
        except urllib.error.URLError as exc:
            raise BankError(0, str(exc.reason)) from exc
