import sqlite3
from datetime import datetime

def create_tables():
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()

    try:
        # Enable foreign keys
        curr.execute('PRAGMA foreign_keys=OFF;')

        # Ensure columns exist in items table
        try:
            curr.execute('ALTER TABLE items ADD COLUMN batch TEXT')
        except sqlite3.OperationalError:
            pass
        try:
            curr.execute('ALTER TABLE items ADD COLUMN expiry TEXT')
        except sqlite3.OperationalError:
            pass

        curr.execute('PRAGMA foreign_keys=ON;')

        # Create invoices table
        curr.execute('''CREATE TABLE IF NOT EXISTS invoices(
            number INTEGER PRIMARY KEY,
            date TEXT DEFAULT (DATE('now')),
            Doctor TEXT,
            state TEXT DEFAULT '05',
            amount_words TEXT,
            discount REAL,
            cgst REAL,
            sgst REAL,
            total REAL,
            subtotal REAL
        )''')

        # Create items table
        curr.execute('''CREATE TABLE IF NOT EXISTS items(
            name TEXT,
            hsn_code TEXT,
            pack TEXT,
            qty REAL,
            free REAL,
            rate REAL,
            amount REAL,
            batch TEXT,
            expiry TEXT
        )''')

        # Create medicines table with 'purchase_price', 'batch', 'expiry', and 'mrp'
        curr.execute('''CREATE TABLE IF NOT EXISTS medicines(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            hsn_code TEXT,
            batch TEXT,
            expiry TEXT,
            pack TEXT,
            rate REAL,
            mrp REAL,
            purchase_price REAL,
            qty REAL,
            amount REAL
        )''')

        conn.commit()

    except sqlite3.Error as e:
        print(f"Error while creating tables: {e}")
    finally:
        conn.close()


def store_data(invoice_data, medicines, tax_details):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()

    try:
        # Extract tax details
        amount_words = tax_details.get('amount_words', '')
        discount = tax_details.get('discount', 0)
        cgst = tax_details.get('cgst', 0)
        sgst = tax_details.get('sgst', 0)
        total = tax_details.get('total', 0)
        subtotal = tax_details.get('subtotal', 0)

        # Insert invoice data into the invoices table
        curr.execute('''INSERT INTO invoices(number, date, Doctor, state, amount_words, discount, cgst, sgst, total, subtotal)
                        VALUES(?,?,?,?,?,?,?,?,?,?)''',
                     (invoice_data['number'], invoice_data['date'], invoice_data['Doctor'],
                      invoice_data.get('state', '05'), amount_words, discount, cgst, sgst, total, subtotal))

        # Insert each medicine/item into the items table
        for item in medicines:
            curr.execute('''INSERT INTO items(name, hsn_code, pack, qty, free, rate, amount, batch, expiry)
                            VALUES(?,?,?,?,?,?,?,?,?)''',
                         (item.get('name', ""), item.get('hsn', ""), item.get('pack'),
                          item.get('qty', 0), item.get('free', 0), item.get('rate', 0),
                          item.get('amount', 0), item.get('batch', ""), item.get('expiry', "")))

        conn.commit()

    except sqlite3.Error as e:
        print(f"Error while storing data: {e}")
        conn.rollback()
    finally:
        conn.close()


# Fetch all medicines
def get_medicines():
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()
    curr.execute('SELECT * FROM medicines')
    medicines = curr.fetchall()
    conn.close()
    return medicines


# Add a new medicine
def add_medicine(name, hsn, pack, rate, qty, purchase_price, batch, expiry, mrp):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()
    amount = qty * rate

    try:
        curr.execute('''INSERT INTO medicines (name, hsn, batch, expiry, pack,rate ,mrp, purchase_price,qty, amount) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                        (name, hsn, batch, expiry, pack,rate,mrp, purchase_price,qty, amount))

        conn.commit()
    except sqlite3.IntegrityError:
        print(f"{name} already exists in the database.")
    except sqlite3.Error as e:
        print(f"Error while adding medicine: {e}")
    finally:
        conn.close()


# Update medicine details
def update_medicine(name, mrp, rate, purchase_price, batch, expiry):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()

    try:
        curr.execute('''UPDATE medicines SET mrp=?, rate=?, purchase_price=?, batch=?, expiry=? WHERE name=?''',
                     (mrp, rate, purchase_price, batch, expiry, name))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error while updating medicine: {e}")
    finally:
        conn.close()


# Delete medicine
def delete_medicine(id):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()
    try:
        curr.execute('DELETE FROM medicines WHERE id=?', (id,))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error while deleting medicine: {e}")
    finally:
        conn.close()


if __name__ == '__main__':
    create_tables()
    print("Tables created successfully.")
