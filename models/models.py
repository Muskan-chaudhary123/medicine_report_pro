from utils import db

class TaxDetail(db.Model):
    __tablename__ = 'tax_details'
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'))
    amount_words = db.Column(db.String)
    discount = db.Column(db.Float)
    cgst = db.Column(db.Float)
    sgst = db.Column(db.Float)
    total = db.Column(db.Float)
    subtotal = db.Column(db.Float)
    invoice = db.relationship('Invoice', backref=db.backref('tax_details', uselist=False))

class InvoiceMedicine(db.Model):
    __tablename__ = 'invoice_medicines'
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'))
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'))
    qty = db.Column(db.Integer)
    amount = db.Column(db.Float)
    invoice = db.relationship('Invoice', backref=db.backref('invoice_medicines', cascade="all, delete-orphan"))
    medicine = db.relationship('Medicine')