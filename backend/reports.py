from backend.sales import get_sales
from backend.products import get_product_by_ref
from backend.charges import get_total_charges_by_month
from datetime import datetime, timedelta

# -----------------------------
# DAILY STATS
# -----------------------------
def get_daily_stats(date_str):
    """
    date_str: "YYYY-MM-DD"
    Returns revenue, cost, profit, number of sales
    """
    sales = get_sales(date_str, date_str)
    revenue = 0
    cost = 0
    for sale in sales:
        _, product_ref, product_name, selling_price, quantity, timestamp = sale
        product = get_product_by_ref(product_ref)
        buying_price = product[5]  # index 5 = buying_price
        revenue += selling_price * quantity
        cost += buying_price * quantity

    profit = revenue - cost
    return {
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "num_sales": len(sales)
    }

# -----------------------------
# MONTHLY STATS
# -----------------------------
def get_monthly_stats(year, month):
    """
    Returns revenue, cost, profit, charges, net profit
    """
    start_date = f"{year}-{month:02}-01"
    end_date = (datetime(year, month, 1) + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    end_date_str = end_date.strftime("%Y-%m-%d")

    sales = get_sales(start_date, end_date_str)
    revenue = 0
    cost = 0
    for sale in sales:
        _, product_ref, product_name, selling_price, quantity, timestamp = sale
        product = get_product_by_ref(product_ref)
        buying_price = product[5]
        revenue += selling_price * quantity
        cost += buying_price * quantity

    charges = get_total_charges_by_month(year, month)
    profit = revenue - cost
    net_profit = profit - charges
    return {
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "charges": charges,
        "net_profit": net_profit
    }

# -----------------------------
# BEST SELLERS
# -----------------------------
def get_best_sellers(year, month, top_n=5):
    """
    Returns top N products sold in the given month
    """
    start_date = f"{year}-{month:02}-01"
    end_date = (datetime(year, month, 1) + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    end_date_str = end_date.strftime("%Y-%m-%d")

    sales = get_sales(start_date, end_date_str)
    product_totals = {}

    for sale in sales:
        _, product_ref, product_name, selling_price, quantity, timestamp = sale
        if product_ref in product_totals:
            product_totals[product_ref]["quantity"] += quantity
        else:
            product_totals[product_ref] = {"name": product_name, "quantity": quantity}

    sorted_products = sorted(product_totals.values(), key=lambda x: x["quantity"], reverse=True)
    return sorted_products[:top_n]


# -----------------------------
# TODAY'S SALES LIST
# -----------------------------
def get_todays_sales(date_str):
    """
    Returns list of sales grouped by sale ID.
    Each sale = {id, timestamp, product_count, total, products: [name, qty, price]}
    """
    sales = get_sales(date_str, date_str)
    sales_data = {}

    for sale in sales:
        sale_id, product_ref, product_name, selling_price, quantity, timestamp = sale
        time_str = timestamp.split(" ")[1][:5] if " " in timestamp else timestamp[:5]
        total_price = selling_price * quantity

        if sale_id not in sales_data:
            sales_data[sale_id] = {
                "id": sale_id,
                "timestamp": time_str,
                "product_count": 0,
                "total": 0,
                "products": []
            }
        sales_data[sale_id]["product_count"] += quantity
        sales_data[sale_id]["total"] += total_price
        sales_data[sale_id]["products"].append({
            "name": product_name,
            "quantity": quantity,
            "price": selling_price
        })

    return sorted(sales_data.values(), key=lambda x: x["timestamp"])
