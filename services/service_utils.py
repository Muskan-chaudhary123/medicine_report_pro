from utils import get_db_connection


# Get Next Invoice Number
def get_next_invoice_number():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(MAX(number), 0) + 1 FROM invoices")
    next_number = cursor.fetchone()[0] or 1
    conn.close()
    return next_number


