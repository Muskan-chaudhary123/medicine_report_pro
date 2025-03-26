import sqlite3
from datetime import datetime


def create_tables():
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()

    try:
        curr.execute('PRAGMA foreign_keys=ON;')

        # Create invoices table (auto-incremented number)
        curr.execute('''CREATE TABLE IF NOT EXISTS invoices(
            number INTEGER PRIMARY KEY AUTOINCREMENT,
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
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number INTEGER,
            name TEXT,
            hsn_code TEXT,
            pack TEXT,
            qty REAL,
            rate REAL,
            amount REAL,
            batch TEXT,
            expiry TEXT,
            FOREIGN KEY (invoice_number) REFERENCES invoices(number) ON DELETE CASCADE
        )''')

        # Create medicines table with unique constraint on name & batch
        curr.execute('''CREATE TABLE IF NOT EXISTS medicines(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            hsn_code TEXT,
            batch TEXT NOT NULL,
            expiry TEXT,
            pack TEXT,
            rate REAL,
            mrp REAL,
            purchase_price REAL,
            qty REAL,
            amount REAL,
            UNIQUE(name, batch)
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
        curr.execute("PRAGMA foreign_keys = ON;")

        print(f"DEBUG: tax_details = {tax_details}")

        # Extract tax details
        amount_words = tax_details.get('amount_words', '')
        discount_amount = float(tax_details.get('discount', 0))
        """if discount_amount == 0:
            discount_amount = 100"""
        cgst = tax_details.get('cgst', 0)
        sgst = tax_details.get('sgst', 0)
        total = tax_details.get('total', 0)
        subtotal = tax_details.get('subtotal', 0)
        doctor = invoice_data['Doctor']
        state = invoice_data.get('state', '05')

        print(f"DEBUG: Extracted Discount = {discount_amount}")

        # Insert invoice data (auto-increment number)
        curr.execute('''INSERT INTO invoices(date, Doctor, state, amount_words, discount, cgst, sgst, total, subtotal)
                        VALUES(?,?,?,?,?,?,?,?,?)''',
                     (datetime.today().strftime('%Y-%m-%d'), doctor, state, amount_words, discount_amount, cgst, sgst, total,
                      subtotal))
        invoice_number = curr.lastrowid  # Get the newly created invoice number

        # Insert each medicine/item into the items table
        for item in medicines:
            name = item.get('name', "Unknown")
            batch = item.get('batch', "")
            qty = item.get('qty', 0)

            curr.execute('''INSERT INTO items(name, hsn_code, pack, qty, rate, amount, batch, expiry, invoice_number)
                            VALUES(?,?,?,?,?,?,?,?,?)''',
                         (name, item.get('hsn', ""), item.get('pack'),
                          qty, item.get('rate', 0), item.get('amount', 0), batch, item.get('expiry', ""),
                          invoice_number))

            if name != "Unknown" and batch:
                # Check if medicine already exists
                curr.execute("SELECT id FROM medicines WHERE name = ? AND batch = ?", (name, batch))
                existing_medicine = curr.fetchone()

                if not existing_medicine:
                    curr.execute('''INSERT INTO medicines(name, hsn_code, pack, rate, qty, purchase_price, batch, expiry, mrp, amount)
                                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                                 (name, item.get('hsn', ""), item.get('pack'),
                                  item.get('rate', 0), qty, item.get('purchase_price', 0),
                                  batch, item.get('expiry', ""), item.get('mrp', 0), item.get('amount', 0)))
                else:
                    print(f"🔁 Medicine {name} (Batch {batch}) already exists. Skipping insert.")

        conn.commit()
    except sqlite3.Error as e:
        print(f"Error while storing data: {e}")
        conn.rollback()
    finally:
        conn.close()



def get_medicines():
    conn = sqlite3.connect('invoice_data.db')
    conn.row_factory = sqlite3.Row
    curr = conn.cursor()
    curr.execute('SELECT * FROM medicines')
    medicines = {row['id']: dict(row) for row in curr.fetchall()}  # Changed key from batch to id
    conn.close()
    return medicines


def add_or_update_medicine(name, hsn, pack, rate, qty, purchase_price, batch, expiry, mrp):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()
    amount = qty * rate

    try:
        curr.execute('SELECT id FROM medicines WHERE name = ? AND batch = ?', (name, batch))
        existing_medicine = curr.fetchone()

        if existing_medicine:
            curr.execute('''UPDATE medicines SET hsn_code=?, pack=?, rate=?, qty=?, purchase_price=?, expiry=?, mrp=?, amount=?
                            WHERE id=?''',
                         (hsn, pack, rate, qty, purchase_price, expiry, mrp, amount, existing_medicine[0]))
            print(f"🔄 Updated Medicine: {name} (Batch {batch})")
        else:
            curr.execute('''INSERT INTO medicines (name, hsn_code, pack, rate, qty, purchase_price, batch, expiry, mrp, amount)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                         (name, hsn, pack, rate, qty, purchase_price, batch, expiry, mrp, amount))
            print(f"✅ Inserted New Medicine: {name} (Batch {batch})")

        conn.commit()
    except sqlite3.Error as e:
        print(f"Error while adding/updating medicine: {e}")
    finally:

        conn.close()


if __name__ == '__main__':
    create_tables()
    print("Tables created successfully.")
