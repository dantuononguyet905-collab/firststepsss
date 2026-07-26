import os
import argparse
from datetime import datetime, timedelta
from ozon_api import OzonClient
from analytics import calculate_financials

def main():
    parser = argparse.ArgumentParser(description="Fetch and analyze Ozon Seller financial data.")
    parser.add_argument("--days", type=int, default=30, help="Number of days to fetch data for (default: 30)")
    args = parser.parse_args()

    print(f"Initializing Ozon API Client...")
    try:
        client = OzonClient()
    except ValueError as e:
        print(f"Error: {e}")
        print("Please set OZON_CLIENT_ID and OZON_API_KEY in your environment or .env file.")
        return

    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=args.days)

    # Format according to ISO 8601, required by Ozon
    date_to = end_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    date_from = start_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")

    print(f"Fetching transactions from {date_from} to {date_to}...")
    try:
        operations = client.get_transactions(filter_date_from=date_from, filter_date_to=date_to)
        print(f"Successfully fetched {len(operations)} operations.")
    except Exception as e:
        print(f"Failed to fetch transactions: {e}")
        return

    print("Analyzing financial data...")
    financials = calculate_financials(operations)

    print("\n--- Financial Report ---")
    for key, value in financials.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.2f} ₽")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")

    print("------------------------")

if __name__ == "__main__":
    main()
