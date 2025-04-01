from models.invoice_models import Invoice
from utils import db

# Get Next Invoice Number
def get_next_invoice_number():
    last_invoice = db.session.query(Invoice).order_by(Invoice.number.desc()).first()
    return last_invoice.number + 1 if last_invoice and last_invoice.number else 1

