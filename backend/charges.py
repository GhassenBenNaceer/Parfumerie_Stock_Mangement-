from backend.database import get_connection

# -----------------------------
# ADD CHARGE
# -----------------------------
def add_charge(description, amount):
    """
    Add a monthly charge (employee, bills, rent).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO charges (description, amount)
        VALUES (?, ?)
    """, (description, amount))
    conn.commit()
    conn.close()


# -----------------------------
# GET CHARGES BY MONTH
# -----------------------------
def get_charges_by_month(year, month):
    """
    Returns all charges for a specific month (1-12).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM charges
        WHERE strftime('%Y', timestamp) = ? AND strftime('%m', timestamp) = ?
    """, (str(year), f"{month:02}"))
    charges = cursor.fetchall()
    conn.close()
    return charges


# -----------------------------
# GET TOTAL CHARGES BY MONTH
# -----------------------------
def get_total_charges_by_month(year, month):
    """
    Returns total sum of charges for the month.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT SUM(amount) FROM charges
        WHERE strftime('%Y', timestamp) = ? AND strftime('%m', timestamp) = ?
    """, (str(year), f"{month:02}"))
    total = cursor.fetchone()[0] or 0
    conn.close()
    return total
