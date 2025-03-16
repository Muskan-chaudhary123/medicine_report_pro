from flask import Flask, render_template, request, send_file, redirect, url_for
import sqlite3
import os
from datetime import datetime
from report2 import generate_invoice as generate_invoice_pdf  # Corrected import
from invoice_db import  store_data
app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('invoice_data.db')  # Replace with your database file
    conn.row_factory = sqlite3.Row  # This ensures we get data as rows (like dicts)
    return conn

# Function to get the next invoice number
def get_next_invoice_number():
    conn = sqlite3.connect('invoice_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(MAX(number), 0) + 1 FROM invoices")
    next_number = cursor.fetchone()[0]
    conn.close()
    return next_number

# Route to display the invoice form
@app.route('/')
def index():
    conn = sqlite3.connect('invoice_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price,qty,amount FROM medicines")
    medicines = [
        {"name": row[0], "hsn_code": row[1], "batch": row[2], "expiry": row[3], "pack": row[4],
         "rate": row[5], "mrp": row[6], "purchase_price": row[7],"quantity":row[8],"amount":row[9]}
        for row in cursor.fetchall()
    ]
    conn.close()
    return render_template("index.html", medicines=medicines)


# Route to generate invoice
from invoice_db import store_data  # Import the store_data function


@app.route('/generate_invoice', methods=['POST'])
def generate_invoice():
    try:

        invoice_number = get_next_invoice_number()  # Function to get the next invoice number
        invoice_date = datetime.now().strftime('%Y-%m-%d')  # Current date
        doctor = request.form.get('Doctor', 'Unknown')  # Get doctor name from form
        state_code = request.form.get('state', '05')  # Get state code, default is '05'

        medicines = []
        total_amount = 0  # To calculate total amount for words

        conn = sqlite3.connect('invoice_data.db')  # Connect to the database
        cursor = conn.cursor()  #
        cursor.execute("SELECT batch, name, hsn_code, pack, expiry, mrp FROM medicines")
        db_medicines = {row[0]: row[1:] for row in cursor.fetchall()}
        conn.close()

        index = 1
        while f"quantity_{index}" in request.form:
            batch = request.form.get(f"batch_{index}")  # Medicine Name
            qty = int(request.form.get(f"quantity_{index}", 0))  # Quantity
            rate = float(request.form.get(f"rate_{index}", 0))  # Rate
            purchase_price = float(request.form.get(f"purchase_price_{index}", 0))

            if batch and qty > 0:
                name, hsn_code, pack , expiry,mrp = db_medicines.get(batch, ("Unknown", "", "","",0))
                amount = qty * rate
                total_amount += amount

                # Add item to medicines list
                medicines.append({
                    "name": name,
                    "hsn": hsn_code,
                    "pack": pack,
                    "rate": rate,
                    "qty": qty,
                    "amount": amount,
                    "purchase_price": purchase_price,
                    "batch": batch,  # Make sure batch is added here
                    "expiry": expiry,  # Make sure expiry is added here
                    "mrp": mrp

                })
            index += 1

        subtotal = sum(item["amount"] for item in medicines)  # Sum all item amounts
        discount = float(request.form.get("discount", 0))  # Get discount from form
        sgst = subtotal * 0.05  # 5% SGST
        cgst = subtotal * 0.05  # 5% CGST
        total = subtotal - discount + sgst + cgst
        # Convert total amount to words
        from num2words import num2words
        amount_words = num2words(total_amount, lang='en').capitalize() + " Only"

        # Prepare invoice details
        invoice_data = {
            "number": invoice_number,
            "date": invoice_date,
            "Doctor": doctor,  # Doctor's name
            "state": state_code,
            "amount_words": amount_words,
            "total": total,
            "subtotal": subtotal
        }
        # Prepare tax details
        tax_details = {
            'amount_words': amount_words,
            'discount': discount,
            'cgst': cgst,
            'sgst': sgst,
            'total': total,
            'subtotal': subtotal
        }


        store_data(invoice_data, medicines, tax_details)

        # Generate invoice PDF
        pdf_path = f"invoices/invoice_{invoice_number}.pdf"
        if not os.path.exists("invoices"):
            os.makedirs("invoices")

        generate_invoice_pdf(invoice_data, medicines, pdf_path)

        return send_file(pdf_path, as_attachment=True)
    except Exception as e:
        return f"An error occurred: {str(e)}", 500


# Route to update prices
@app.route('/update_prices', methods=['GET', 'POST'])
def update_prices():
    conn = sqlite3.connect('invoice_data.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        action = request.form.get('action')

        for key, value in request.form.items():
            if key.startswith("mrp_"):
                medicine_name = key.split("_", 1)[1]
                mrp = float(request.form.get(f"mrp_{medicine_name}", 0))
                rate = float(request.form.get(f"rate_{medicine_name}", 0))
                purchase_price = float(request.form.get(f"purchase_price_{medicine_name}", 0))

                cursor.execute(
                    "UPDATE medicines SET mrp=?, rate=?, purchase_price=? WHERE name=?",
                    (mrp, rate, purchase_price, medicine_name)
                )

        conn.commit()
        if action == "set":
            return redirect(url_for('index'))  # Redirect to index after setting prices

    cursor.execute("SELECT name, mrp, rate, purchase_price FROM medicines")
    medicines = [
        {"name": row[0], "mrp": row[1], "rate": row[2], "purchase_price": row[3]}
        for row in cursor.fetchall()
    ]
    conn.close()
    return render_template("update_prices.html", medicines=medicines)

if __name__ == '__main__':
    app.run(debug=True)