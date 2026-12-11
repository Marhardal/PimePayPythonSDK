import httpx
from urllib.parse import quote

class Client:
    def __init__(self, base_url: str, secret_key: str):
        self.base_url = base_url.rstrip("/")
        self._secret_key = secret_key
        
    def list_operators(self, country: str) -> list[dict]:
        url = f"{self.base_url}/mobile-money/operators"
        headers = {"Authorization": f"Bearer {self._secret_key}"}

        response = httpx.get(url, params={"country": country}, headers=headers)
        response.raise_for_status()

        return response.json()["data"]
    
    def get_payment(self, reference: str) -> dict:
        url = f"{self.base_url}/v1/payments/{quote(reference, safe='')}"
        headers = {"Authorization": f"Bearer {self._secret_key}"}
        
        response = httpx.get(url, headers=headers)
        response.raise_for_status()
        
        return response.json()["data"]