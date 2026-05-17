import mysql.connector
import os

# ─────────────────────────────────────────────────────────────
# Database Configuration
# Replace password with your actual MySQL root password
# ─────────────────────────────────────────────────────────────
DB_CONFIG = {
    'host':      os.getenv('DB_HOST',     'sql12.freesqldatabase.com'),
    'user':      os.getenv('DB_USER',     'sql12827169'),
    'password':  os.getenv('DB_PASSWORD', 'E8GVJwhW4a'),   # <── change this
    'database':  os.getenv('DB_NAME',     'sql12827169'),
    'charset':   'utf8mb4',
    'autocommit': False,
    'connection_timeout': 30,
}


def get_db_connection():
    """Return a fresh MySQL connection."""
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


def execute_query(query, params=None, fetch=False, fetch_one=False):
    """
    Execute a parameterized SQL query safely.

    Args:
        query     : SQL string with %s placeholders
        params    : tuple of values for placeholders
        fetch     : if True, return all rows (SELECT many)
        fetch_one : if True, return a single row (SELECT one)

    Returns:
        list | dict | int  (rows / lastrowid)
    """
    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    result = None
    try:
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
        elif fetch_one:
            result = cursor.fetchone()
        else:
            conn.commit()
            result = cursor.lastrowid
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
    return result
