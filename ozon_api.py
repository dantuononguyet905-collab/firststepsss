import os
import requests
from dotenv import load_dotenv

load_dotenv()

class OzonClient:
    def __init__(self, client_id=None, api_key=None):
        self.client_id = client_id or os.getenv('OZON_CLIENT_ID')
        self.api_key = api_key or os.getenv('OZON_API_KEY')

        if not self.client_id or not self.api_key:
            raise ValueError("Ozon API credentials must be provided either as arguments or via environment variables (OZON_CLIENT_ID, OZON_API_KEY).")

        self.base_url = "https://api-seller.ozon.ru"
        self.headers = {
            "Client-Id": self.client_id,
            "Api-Key": self.api_key,
            "Content-Type": "application/json"
        }

    def get_transactions(self, filter_date_from, filter_date_to, operation_type=None, transaction_type="all"):
        """
        Fetches the transaction list from /v3/finance/transaction/list.

        Args:
            filter_date_from (str): Start date in ISO 8601 format (e.g., '2023-11-01T00:00:00.000Z')
            filter_date_to (str): End date in ISO 8601 format
            operation_type (list): List of operation types to filter by (optional)
            transaction_type (str): Type of transaction, default "all"

        Returns:
            list: A list of operations
        """
        url = f"{self.base_url}/v3/finance/transaction/list"

        payload = {
            "filter": {
                "date": {
                    "from": filter_date_from,
                    "to": filter_date_to
                },
                "operation_type": operation_type or [],
                "transaction_type": transaction_type
            },
            "page": 1,
            "page_size": 1000
        }

        all_operations = []

        while True:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()

            data = response.json().get("result", {})
            operations = data.get("operations", [])
            all_operations.extend(operations)

            page_count = data.get("page_count", 0)
            if payload["page"] >= page_count:
                break

            payload["page"] += 1

        return all_operations
