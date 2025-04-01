from flask import Flask, render_template, request, send_file, redirect, url_for, jsonify
import os
from datetime import datetime
from models.invoice_models import Invoice
from models.medicine_model import Medicine
from models.models import TaxDetail
from report2 import generate_invoice as generate_invoice_pdf
from invoice_db import store_data
from num2words import num2words
from services.service_utils import get_next_invoice_number
from utils import get_logger,  configure_sqlalchemy, db

app = Flask(__name__)

app_logger = get_logger()
configure_sqlalchemy(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    try:
        medicines = Medicine.query.all()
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
            app_logger.warning("Medicine name or batch is missing!")
            return "Medicine name and batch number are required!", 400
        app_logger.info(f"Adding new medicine: {name}, batch: {batch}")


        hsn_code = request.form.get("hsn_code")
        expiry = request.form.get("expiry")
        pack = request.form.get("pack")
        rate = float(request.form.get("rate", 0) or 0)
        mrp = float(request.form.get("mrp", 0) or 0)
        purchase_price = float(request.form.get("purchase_price", 0) or 0)
        qty = int(request.form.get("qty", 0) or 0)
        amount = rate * qty

        medicine = Medicine(name=name, hsn_code=hsn_code, batch=batch,purchase_price=purchase_price,expiry=expiry,
                            pack=pack, mrp=mrp, rate=rate)
        db.session.add(medicine)
        db.session.commit()
        return redirect(url_for('index'))

    except Exception as e:
        app_logger.exception(f"Error adding medicine: {e}")
        return f"Error: {str(e)}", 500


# Delete Medicine
@app.route('/delete_medicine/<string:hsn_code>', methods=['DELETE'])
def delete_medicine(hsn_code):
    try:
        app.logger.info(f"Deleting medicine with HSN Code: {hsn_code}")
        medicines = db.session.execute(
            db.select(Medicine).filter_by(hsn_code=hsn_code)
        ).scalars().all()

        if not medicines:
            return jsonify({"error":"Medicine not fount"}),400

        for medicine in medicines:
            db.session.delete(medicine)

        db.session.commit()

        return jsonify({"message": "Medicine deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error deleting medicine with HSN CODE {hsn_code}:{str(e)}")
        return jsonify({"error": "An error occurred while deleting medicine"}), 500

# Update Prices
@app.route('/update_prices', methods=['GET', 'POST'])
def update_prices():
    if request.method == 'POST':
        action = request.form.get("action")
        try:
            app_logger.info(f"Received update prices request with action: {action}")
            for key in request.form:
                if key.startswith("medicine_"):
                    index = key.split("_")[1]
                    name = request.form.get(f"medicine_{index}")
                    hsn_code = request.form.get(f"hsn_{index}")
                    rate = float(request.form.get(f"rate_{index}", "0") or "0")
                    mrp = float(request.form.get(f"mrp_{index}", 0))
                    purchase_price = float(request.form.get(f"purchase_price_{index}", 0))

                    medicine = Medicine.query.filter_by(hsn_code=hsn_code).first()

                    if medicine:
                        medicine.name = name
                        medicine.rate = rate
                        medicine.mrp = mrp
                        medicine.purchase_price = purchase_price
                        app_logger.info(f"Updated medicine {name}")

            db.session.commit()
            app_logger.info("Prices updated and changes committed to the database.")

            if action == "set_price":
                app_logger.info("Redirecting to index after 'set_price' action.")
                return redirect(url_for('index'))
            else:
                app_logger.info("Redirecting back to update prices after non-'set_price' action.")
                return redirect(url_for('update_prices'))

        except Exception as e:
            db.session.rollback()
            app_logger.error(f"Error occurred while updating prices: {str(e)}")
            return f"An error occurred: {str(e)}", 500
        finally:
            db.session.close()

    else:
        app_logger.info("Rendering the 'update_prices' page")
        medicines = Medicine.query.all()
        return render_template("update_prices.html", medicines=medicines)


@app.route('/generate_invoice', methods=['POST', 'GET'])
def generate_invoice():
    if request.method == 'GET':
        return redirect(url_for('update_prices'))

    try:
        invoice_number = get_next_invoice_number()
        print("Generated Invoice Number:", invoice_number)
        while db.session.query(Invoice).filter_by(number=invoice_number).first():
            invoice_number += 1
            app_logger.info(f"Invoice number {invoice_number} already exists. Incrementing to next number.")

        invoice_date = datetime.now().strftime('%Y-%m-%d')
        doctor = request.form.get('doctor', 'Unknown')
        state_code = request.form.get('state', '05')
        medicine_names = request.form.getlist('medicine[]')
        hsn_codes = request.form.getlist('hsn[]')
        batch_numbers = request.form.getlist('batch[]')
        expiry_dates = request.form.getlist('expiry[]')
        packs = request.form.getlist('pack[]')
        rates = request.form.getlist('rate[]')
        mrps = request.form.getlist('mrp[]')
        purchase_prices = request.form.getlist('purchase_price[]')
        quantities = request.form.getlist('quantity[]')
        # New Discount Field

        list_lengths = [len(medicine_names), len(hsn_codes), len(batch_numbers), len(expiry_dates),
                        len(packs), len(rates), len(mrps), len(purchase_prices), len(quantities), ]
        if len(set(list_lengths)) > 1:
            app_logger.error(f"Error: Mismatched list lengths {list_lengths}")
            return f"Error: Mismatched list lengths {list_lengths}", 400

        medicines = []
        total_amount = 0
        existing_medicines = {med.batch: med for med in Medicine.query.all()}

        for i in range(len(batch_numbers)):  # Loop through all medicines
            batch = batch_numbers[i]
            qty = int(quantities[i]) if quantities[i] else 0
            rate = float(rates[i]) if rates[i] else 0
            amount = qty * rate
            total_amount += amount

            if batch in existing_medicines:
                medicine = existing_medicines[batch]
                app_logger.info(f"Found existing medicine with batch {batch}. No new record added.")

            else:
                medicine = Medicine(
                    name=medicine_names[i],
                    hsn_code=hsn_codes[i],
                    batch=batch,
                    expiry=expiry_dates[i],
                    pack=packs[i],
                    rate=float(rates[i]),
                    mrp=float(mrps[i]),
                    purchase_price=float(purchase_prices[i])
                )
                db.session.add(medicine)
                db.session.commit()
                app_logger.info(f"New medicine added: {medicine.name} (HSN Code: {hsn_codes[i]}, Batch: {batch})")

        medicines.append({
            "name": medicine.name, "hsn_code": medicine.hsn_code, "pack": medicine.pack,
            "rate": medicine.rate,
            "qty": qty, "amount": amount, "purchase_price": medicine.purchase_price, "batch": medicine.batch,
            "expiry": medicine.expiry, "mrp": medicine.mrp
        })

        # Invoice calculations
        subtotal = total_amount
        discount_amounts = request.form.getlist("discount_amount[]")
        discount_amount = sum(float(d) for d in discount_amounts if d)
        sgst = subtotal * 0.05
        cgst = subtotal * 0.05
        total = subtotal - discount_amount + sgst + cgst
        amount_words = num2words(total, lang='en').capitalize() + " Only"

        # Invoice data dictionary
        invoice = Invoice(number=invoice_number,date=invoice_date,doctor=doctor,state=state_code,amount_words=amount_words,net_total= total,subtotal=subtotal,discount=discount_amount)
        invoice.number=invoice_number
        db.session.add(invoice)
        db.session.commit()

        tax = TaxDetail(invoice_id=invoice.id,amount_words=amount_words,discount=discount_amount,cgst=cgst,sgst=sgst,total=total,subtotal=subtotal)
        db.session.add(tax)
        db.session.commit()
        invoice_data = {
            "number": invoice.number,
            "date": invoice.date,
            "doctor": invoice.doctor,
            "state": invoice.state,
            "amount_words": invoice.amount_words,
            "net_total": invoice.net_total,
            "subtotal": invoice.subtotal,
            "discount": invoice.discount
        }

        tax_details = {
            "amount_words": tax.amount_words,
            "discount": tax.discount,
            "cgst": tax.cgst,
            "sgst": tax.sgst,
            "total": tax.total,
            "subtotal": tax.subtotal
        }
        # Store invoice details in DB
        store_data(invoice_data, medicines, tax_details)
        app_logger.info(f"Stored invoice details in database for invoice {invoice_number}")

        # Generate PDF invoice
        pdf_path = f"invoices/invoice_{invoice_number}.pdf"
        os.makedirs("invoices", exist_ok=True)
        print("Generating Invoice PDF at:", pdf_path)

        if not invoice_number:
            raise ValueError("Invoice number is missing!")

        generate_invoice_pdf(invoice, medicines, pdf_path)

        return send_file(pdf_path, as_attachment=True)

    except Exception as e:
        db.session.rollback()
        return f"An error occurred: {str(e)}", 500


if __name__ == '__main__':
    app.run(debug=False)