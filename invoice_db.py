from datetime import datetime
from models.invoice_models import Invoice
from models.medicine_model import Medicine
from models.models import TaxDetail
from utils import db


def store_data(invoice_data, medicines, tax_details):
    try:
        # Extract tax details
        amount_words = tax_details.get('amount_words', '')
        discount_amount = float(tax_details.get('discount', 0))
        cgst = tax_details.get('cgst', 0)
        sgst = tax_details.get('sgst', 0)
        total = tax_details.get('total', 0)
        subtotal = tax_details.get('subtotal', 0)
        net_total = subtotal - discount_amount
        doctor = invoice_data.get('doctor')
        state = invoice_data.get('state', '05')
        invoice_number = invoice_data.get('number')

        # Create new invoice
        invoice = Invoice(
            number = invoice_number,
            date=datetime.today().strftime('%Y-%m-%d'),
            doctor=doctor,
            state=state,
            amount_words=amount_words,
            net_total=net_total,
            subtotal=subtotal,
            discount=discount_amount
        )
        db.session.add(invoice)
        db.session.commit()

        # Store tax details
        tax = TaxDetail(
            invoice_id=invoice.id,
            amount_words=amount_words,
            discount=discount_amount,
            cgst=cgst,
            sgst=sgst,
            total=total,
            subtotal=subtotal
        )
        db.session.add(tax)
        db.session.commit()

        # Insert medicines
        for item in medicines:
            name = item.get('name', "Unknown")
            batch = item.get('batch', "")
            qty = item.get('qty', 0)

            medicine = Medicine.query.filter_by(name=name, batch=batch).first()
            if not medicine:
                medicine = Medicine(
                    name=name,
                    hsn_code=item.get('hsn', ""),
                    pack=item.get('pack', ""),
                    selling_price=item.get('selling_price', 0),
                    qty=qty,
                    purchase_price=item.get('purchase_price', 0),
                    batch=batch,
                    expiry=item.get('expiry', ""),
                    mrp=item.get('mrp', 0)
                )
                db.session.add(medicine)
            else:
                medicine.qty += qty
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error while storing data: {e}")

