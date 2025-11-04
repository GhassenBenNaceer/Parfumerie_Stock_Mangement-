from backend.database import get_connection
from backend.products import adjust_stock, get_product_by_ref
from datetime import datetime

# -----------------------------
# ADD SALE
# -----------------------------
def add_sale(product_ref, quantity):
    """
    Record a sale.
    Decrements stock automatically.
    Returns total sale price.
    """
    product = get_product_by_ref(product_ref)
    if not product:
        raise ValueError("Product not found")

    _, ref, name, brand, size, buying_price, selling_price, stock, barcode = product

    if stock < quantity:
        raise ValueError("Not enough stock")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sales (product_ref, product_name, selling_price, quantity)
        VALUES (?, ?, ?, ?)
    """, (ref, name, selling_price, quantity))
    conn.commit()
    conn.close()

    # Decrease stock
    adjust_stock(ref, -quantity)

    return selling_price * quantity


# -----------------------------
# REMOVE SALE
# -----------------------------
def remove_sale(sale_id):
    """
    Deletes a sale by ID and restores stock.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Get sale info
    cursor.execute("SELECT product_ref, quantity FROM sales WHERE id = ?", (sale_id,))
    sale = cursor.fetchone()
    if not sale:
        conn.close()
        raise ValueError("Sale not found")
    
    product_ref, quantity = sale

    # Delete sale
    cursor.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
    conn.commit()
    conn.close()

    # Restore stock
    adjust_stock(product_ref, quantity)


# -----------------------------
# GET SALES BY DATE RANGE
# -----------------------------
def get_sales(start_date, end_date):
    """
    Returns all sales between start_date and end_date (YYYY-MM-DD).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM sales
        WHERE DATE(timestamp) BETWEEN ? AND ?
        ORDER BY timestamp ASC
    """, (start_date, end_date))
    sales = cursor.fetchall()
    conn.close()
    return sales
