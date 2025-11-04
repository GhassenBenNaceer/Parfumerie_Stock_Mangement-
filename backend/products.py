from backend.database import get_connection

# -----------------------------
# CREATE / ADD PRODUCT
# -----------------------------
def add_product(ref, name, brand, size, buying_price, selling_price, quantity, barcode=None):
    """
    Add a new product to the database.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (ref, name, brand, size, buying_price, selling_price, quantity, barcode)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (ref, name, brand, size, buying_price, selling_price, quantity, barcode))
    conn.commit()
    conn.close()


# -----------------------------
# UPDATE PRODUCT
# -----------------------------
def update_product(ref, **kwargs):
    """
    Update fields of a product.
    Usage: update_product("P001", name="New Name", selling_price=450)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    fields = ", ".join(f"{key} = ?" for key in kwargs.keys())
    values = list(kwargs.values())
    values.append(ref)  # For WHERE clause

    sql = f"UPDATE products SET {fields} WHERE ref = ?"
    cursor.execute(sql, values)
    conn.commit()
    conn.close()


# -----------------------------
# DELETE PRODUCT
# -----------------------------
def delete_product(ref):
    """
    Delete a product by its reference.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE ref = ?", (ref,))
    conn.commit()
    conn.close()


# -----------------------------
# GET PRODUCT BY BARCODE
# -----------------------------
def get_product_by_barcode(barcode):
    """
    Returns product info tuple by barcode.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE barcode = ?", (barcode,))
    product = cursor.fetchone()
    conn.close()
    return product


# -----------------------------
# GET PRODUCT BY REF
# -----------------------------
def get_product_by_ref(ref):
    """
    Returns product info tuple by product reference.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE ref = ?", (ref,))
    product = cursor.fetchone()
    conn.close()
    return product


# -----------------------------
# SEARCH PRODUCTS (BY NAME / PARTIAL)
# -----------------------------
def search_products(name_part):
    """
    Returns a list of products that match the name partially.
    Useful for items without barcode.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE name LIKE ?", ('%' + name_part + '%',))
    products = cursor.fetchall()
    conn.close()
    return products


# -----------------------------
# ADJUST STOCK
# -----------------------------
def adjust_stock(ref, amount):
    """
    Increase or decrease stock quantity.
    Use negative amount to decrement.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE products SET quantity = quantity + ? WHERE ref = ?", (amount, ref))
    conn.commit()
    conn.close()


# -----------------------------
# LIST ALL PRODUCTS
# -----------------------------
def list_all_products():
    """
    Returns all products for display in a table.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY name")
    products = cursor.fetchall()
    conn.close()
    return products
