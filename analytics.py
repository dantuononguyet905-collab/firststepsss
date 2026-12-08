import pandas as pd

def calculate_financials(operations):
    """
    Calculates financial metrics based on Ozon transaction operations.

    Args:
        operations (list): List of dictionaries representing operations from Ozon API.

    Returns:
        pd.DataFrame or dict: Calculated financial summary.
    """
    if not operations:
        return {
            "total_operations": 0,
            "gross_revenue": 0,
            "total_commission_from_services": 0,
            "total_logistics_from_services": 0,
            "net_profit": 0
        }

    df = pd.DataFrame(operations)

    # Ensure amount is numeric (it might be returned as float or int depending on Ozon API,
    # but the transaction list typically returns float values for money)
    if 'amount' in df.columns:
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0)
    else:
        df['amount'] = 0

    # Categorize by operation type (this is a simplified example based on common Ozon operation names)
    # OperationTypes for orders usually start with 'OperationAgentDeliveredToCustomer' etc.
    # Ozon provides services which usually have negative amounts.

    # Total Sales (positive amounts representing sales to customers)
    sales = df[df['amount'] > 0]['amount'].sum()

    # In reality, Ozon provides detailed 'services' breakdown in each operation,
    # but the top-level 'amount' is usually the net change to the seller account for that operation.
    # To be more accurate, we should look into the 'services' array if it exists.

    total_commission = 0
    total_logistics = 0

    if 'services' in df.columns:
        # services is a list of dicts for each row. Let's expand it.
        for services_list in df['services'].dropna():
            for service in services_list:
                service_name = service.get('name', '').lower()
                price = float(service.get('price', 0))

                if 'комиссия' in service_name or 'commission' in service_name:
                    total_commission += price
                elif 'логистик' in service_name or 'доставк' in service_name or 'logistics' in service_name or 'delivery' in service_name:
                    total_logistics += price
                else:
                    # other services can be aggregated or added to logistics/commission depending on business rules
                    pass

    # Net profit is typically the sum of all amounts (sales - expenses)
    # as 'amount' in Ozon finance API reflects the actual money added/subtracted to the balance.
    net_profit = df['amount'].sum()

    # Let's create a simple dictionary result
    return {
        "total_operations": len(df),
        "gross_revenue": sales, # Note: Actual gross revenue calculation might require looking at 'items' price before deductions
        "total_commission_from_services": abs(total_commission),
        "total_logistics_from_services": abs(total_logistics),
        "net_profit": net_profit
    }
