import sqlite3
from sqlite3 import Connection
import os

DB_PATH = os.path.join("data", "store.db")  # Database file location

def get_connection() -> Connection:
    """
    Returns a connection object to the SQLite database.
    Use this in other backend modules to interact with the DB.
    """
    conn = sqlite3.connect(DB_PATH)
    return conn

def create_tables():
    """
    Create tables if they don't exist:
    - products
    - sales
    - charges
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ref TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        brand TEXT,
        size TEXT,
        buying_price REAL NOT NULL,
        selling_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        barcode TEXT UNIQUE
    )
    """)

    # Sales table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_ref TEXT NOT NULL,
        product_name TEXT NOT NULL,
        selling_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Charges / Expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS charges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

# Automatically create tables when this module is imported
if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)  # Ensure data folder exists
    create_tables()
    print("Database and tables created successfully!")
