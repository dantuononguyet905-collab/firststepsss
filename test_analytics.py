import pytest
from analytics import calculate_financials
import pandas as pd

def test_calculate_financials_empty():
    result = calculate_financials([])
    assert result['total_operations'] == 0
    assert result['gross_revenue'] == 0
    assert result['total_commission_from_services'] == 0
    assert result['total_logistics_from_services'] == 0
    assert result['net_profit'] == 0

def test_calculate_financials_with_data():
    mock_operations = [
        {
            "operation_id": 1,
            "operation_type": "OperationAgentDeliveredToCustomer",
            "operation_date": "2023-11-15T12:00:00Z",
            "amount": 1500.0,
            "items": [],
            "services": []
        },
        {
            "operation_id": 2,
            "operation_type": "ClientReturn",
            "operation_date": "2023-11-16T12:00:00Z",
            "amount": -500.0,
            "items": [],
            "services": [
                {"name": "Комиссия за продажу", "price": -50.0},
                {"name": "Логистика", "price": -100.0}
            ]
        },
        {
            "operation_id": 3,
            "operation_type": "OperationAgentDeliveredToCustomer",
            "operation_date": "2023-11-17T12:00:00Z",
            "amount": 2000.0,
            "items": [],
            "services": [
                {"name": "Комиссия", "price": -200.0},
                {"name": "Доставка", "price": -150.0}
            ]
        }
    ]

    result = calculate_financials(mock_operations)

    assert result['total_operations'] == 3
    assert result['gross_revenue'] == 3500.0  # 1500 + 2000
    assert result['total_commission_from_services'] == 250.0 # |-50| + |-200|
    assert result['total_logistics_from_services'] == 250.0 # |-100| + |-150|
    assert result['net_profit'] == 3000.0 # 1500 - 500 + 2000
