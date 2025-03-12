import sqlite3

def create_tables():
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()

    curr.execute('''CREATE TABLE IF NOT EXISTS invoices(
    number TEXT,
    date TEXT,
    customer TEXT,
    state TEXT,
    amount_words TEXT,
    discount REAL,
    cgst REAL,
    sgst REAL,
    total REAL,
    subtotal REAL
    )''')

    curr.execute('''CREATE TABLE IF NOT EXISTS items(
    name TEXT,
    hsn TEXT,
    pack TEXT,
    qty REAL,
    free REAL,
    rate REAL,
    amount REAL
    )''')

    curr.execute('''CREATE TABLE IF NOT EXISTS medicines(
    name TEXT,
    qty REAL,
    amount REAL
    )''')

    conn.commit()

def store_data(invoice_details,items,tax_details):
    conn = sqlite3.connect('invoice_data.db')
    curr = conn.cursor()


    curr.execute('''CREATE TABLE IF NOT EXISTS medicines(
    name TEXT,
    qty REAL,
    amount REAL
    )''')


    amount_words = tax_details.get('amount_words', '')
    discount = tax_details.get('discount', 0)
    cgst = tax_details.get('cgst', 0)
    sgst = tax_details.get('sgst', 0)
    total = tax_details.get('total', 0)
    subtotal = tax_details.get('subtotal', 0)

    curr.execute('''INSERT INTO invoices(number,date,customer,state,amount_words,discount,cgst,sgst,total,subtotal)
    VALUES(?,?,?,?,?,?,?,?,?,?)''',
                 (invoice_details['number'],invoice_details['date'],invoice_details['customer'],invoice_details['state'],
                  amount_words,discount,cgst,sgst,total,subtotal))

    for item in items:
        curr.execute('''INSERT INTO items(name,hsn,pack,qty,free,rate,amount)
        VALUES(?,?,?,?,?,?,?)''',
                     (item['name'],item['hsn'],item['pack'],item['qty'],item['free'],item['rate'],item['amount']))

    curr.execute('''INSERT INTO medicines(name, qty, amount)
    SELECT DISTINCT name, qty, amount FROM items''')


    conn.commit()
    conn.close()
if __name__ == '__main__':
    create_tables()

