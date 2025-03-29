from flask import Flask, render_template, request, send_file, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime

from models.medicine_model import Medicine
from report2 import generate_invoice as generate_invoice_pdf
from invoice_db import store_data
from num2words import num2words

from services.service_utils import get_next_invoice_number
from utils import get_logger, get_db_connection, configure_sqlalchemy, db

app = Flask(__name__)

app_logger = get_logger()
configure_sqlalchemy(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    try:
        medicines = Medicine.query.all()
        # conn = get_db_connection()
        # cursor = conn.cursor()
        # cursor.execute(
        #     "SELECT name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount FROM medicines")
        # medicines = [dict(row) for row in cursor.fetchall()]
        app_logger.info("Loaded data successfully for medicine")
        return render_template("index.html", medicines=medicines)
    except Exception as e:
        app_logger.exception(f"Error loading data:{e}")
        return "Error loading data", 500


@app.route('/add_medicine', methods=['POST','GET'])
def add_medicine():
    try:
        if request.method=='GET':
            return render_template("add_medicine.html")

        name = request.form.get("name")
        batch = request.form.get("batch")

        if not name or not batch:
            return "Medicine name and batch number are required!", 400

        hsn_code = request.form.get("hsn_code")
        expiry = request.form.get("expiry")
        pack = request.form.get("pack")
        rate = float(request.form.get("rate", 0) or 0)
        mrp = float(request.form.get("mrp", 0) or 0)
        purchase_price = float(request.form.get("purchase_price", 0) or 0)
        qty = int(request.form.get("qty", 0) or 0)
        amount = rate * qty

        # conn = get_db_connection()
        # cursor = conn.cursor()
        #
        # sql = """
        #     INSERT INTO medicines (name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount)
        #     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        # """
        # values = (name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount)
        #
        # cursor.execute(sql, values)
        # conn.commit()

        # cursor.execute("SELECT * FROM medicines")
        # data = cursor.fetchall()
        # conn.close()
        medicine = Medicine(name=name, hsn_code=hsn_code, batch=batch,purchase_price=purchase_price,expiry=expiry,
                            pack_size=pack, mrp=mrp, selling_price=rate, amount=amount)
        db.session.add(medicine)
        db.session.commit()
        return redirect(url_for('index'))

    except Exception as e:
        app_logger.exception(f"Error adding medicine: {e}")
        return f"Error: {str(e)}", 500


# Delete Medicine
@app.route('/delete_medicine/<int:medicine_id>', methods=['DELETE'])
def delete_medicine(medicine_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM medicines WHERE id=?', (medicine_id,))
        if not cursor.fetchone():
            return jsonify({"error": "Medicine not found"}), 404
        cursor.execute('DELETE FROM medicines WHERE id=?', (medicine_id,))
        conn.commit()
        return jsonify({"message": "Medicine deleted successfully"}), 200
    except sqlite3.Error as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


# Update Prices
@app.route('/update_prices', methods=['GET', 'POST'])
def update_prices():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        action = request.form.get("action")

        for key in request.form:
            if key.startswith("medicine_"):
                index = key.split("_")[1]
                name = request.form.get(f"medicine_{index}")
                hsn_code = request.form.get(f"hsn_{index}")
                rate = float(request.form.get(f"rate_{index}", 0))
                mrp = float(request.form.get(f"mrp_{index}", 0))
                purchase_price = float(request.form.get(f"purchase_price_{index}", 0))

                cursor.execute("""
                    UPDATE medicines 
                    SET name = ?, rate = ?, mrp = ?, purchase_price = ? 
                    WHERE hsn_code = ?
                """, (name, rate, mrp, purchase_price, hsn_code))

        conn.commit()

        if action == "set_price":
            conn.close()
            return redirect(url_for('index'))
        else:
            return redirect(url_for('update_prices'))

    else:
        # cursor.execute("SELECT name, hsn_code, rate, mrp, purchase_price FROM medicines")
        # medicines = cursor.fetchall()
        # conn.close()
        medicines = Medicine.query.all()
        return render_template("update_prices.html", medicines=medicines)


@app.route('/generate_invoice', methods=['POST', 'GET'])
def generate_invoice():
    if request.method == 'GET':
        return redirect(url_for('update_prices'))

    try:
        invoice_number = get_next_invoice_number()
        invoice_date = datetime.now().strftime('%Y-%m-%d')
        doctor = request.form.get('Doctor', 'Unknown')
        state_code = request.form.get('state', '05')

        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch existing medicines from the database
        cursor.execute(
            "SELECT name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount FROM medicines")
        db_medicines = {row[2]: row for row in cursor.fetchall()}  # Map batch numbers to medicine details

        # Extract list values from form
        medicine_names = request.form.getlist('medicine[]')
        hsn_codes = request.form.getlist('hsn[]')
        batch_numbers = request.form.getlist('batch[]')
        expiry_dates = request.form.getlist('expiry[]')
        pack_sizes = request.form.getlist('pack[]')
        rates = request.form.getlist('rate[]')
        mrps = request.form.getlist('mrp[]')
        purchase_prices = request.form.getlist('purchase_price[]')
        quantities = request.form.getlist('quantity[]')
        # New Discount Field

        list_lengths = [len(medicine_names), len(hsn_codes), len(batch_numbers), len(expiry_dates),
                        len(pack_sizes), len(rates), len(mrps), len(purchase_prices), len(quantities), ]
        if len(set(list_lengths)) > 1:
            return f"Error: Mismatched list lengths {list_lengths}", 400

        medicines = []
        total_amount = 0

        for i in range(len(batch_numbers)):  # Loop through all medicines
            batch = batch_numbers[i]
            qty = int(quantities[i]) if quantities[i] else 0
            rate = float(rates[i]) if rates[i] else 0

            amount = qty * rate
            total_amount += amount

            if batch in db_medicines:
                # If medicine exists, fetch details
                name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, _, _ = db_medicines[batch]
            else:
                # If medicine does not exist, use provided form data
                name = medicine_names[i]
                hsn_code = hsn_codes[i]
                expiry = expiry_dates[i]
                pack = pack_sizes[i]
                rate = float(rates[i])
                mrp = float(mrps[i])
                purchase_price = float(purchase_prices[i])

                # Store new medicine in the database
                cursor.execute(
                    """INSERT INTO medicines (name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (name, hsn_code, batch, expiry, pack, rate, mrp, purchase_price, qty, amount),
                )

            # Store medicine details in the invoice
            medicines.append({
                "name": name, "hsn_code": hsn_code, "pack": pack, "rate": rate, "qty": qty,
                "amount": amount, "purchase_price": purchase_price, "batch": batch,
                "expiry": expiry, "mrp": mrp
            })

        # Invoice calculations
        subtotal = total_amount
        discount_amounts = request.form.getlist("discount_amount[]")  # Get all discount values
        discount_amount = sum(float(d) for d in discount_amounts if d)  # Sum up discounts
        sgst = subtotal * 0.05
        cgst = subtotal * 0.05
        total = subtotal - discount_amount + sgst + cgst
        amount_words = num2words(total, lang='en').capitalize() + " Only"

        print(f"✅ Discount Applied: {discount_amount}")
        print(f"✅ Subtotal: {subtotal}, CGST: {cgst}, SGST: {sgst}, Total: {total}")

        # Invoice data dictionary
        invoice_data = {
            "number": invoice_number, "date": invoice_date, "Doctor": doctor,
            "state": state_code, "amount_words": amount_words, "net_total": total,
            "subtotal": subtotal, "discount": discount_amount
        }

        tax_details = {
            "amount_words": amount_words, "discount": discount_amount, "cgst": cgst,
            "sgst": sgst, "total": total, "subtotal": subtotal
        }

        # Store invoice details in DB
        store_data(invoice_data, medicines, tax_details)

        # Commit changes and close DB connection
        conn.commit()
        conn.close()

        # Generate PDF invoice
        pdf_path = f"invoices/invoice_{invoice_number}.pdf"
        os.makedirs("invoices", exist_ok=True)
        generate_invoice_pdf(invoice_data, medicines, pdf_path)

        return send_file(pdf_path, as_attachment=True)

    except Exception as e:
        return f"An error occurred: {str(e)}", 500


if __name__ == '__main__':
    app.run(debug=True)
