from utils import db

class TaxDetail(db.Model):
    __tablename__ = 'tax_details'
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'))
    amount_words = db.Column(db.String)
    discount = db.Column(db.Float)
    cgst = db.Column(db.Float)
    sgst = db.Column(db.Float)
    total = db.Column(db.Float)
    subtotal = db.Column(db.Float)
    invoice = db.relationship('Invoice', backref=db.backref('tax_details', uselist=False))

    def __init__(self,invoice_id,amount_words,discount,cgst,sgst,total,subtotal):
        self.invoice_id = invoice_id
        self.amount_words = amount_words
        self.discount = discount
        self.cgst = cgst
        self.sgst = sgst
        self.total = total
        self.subtotal = subtotal

class InvoiceMedicine(db.Model):
    __tablename__ = 'invoice_medicines'
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'))
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'))
    qty = db.Column(db.Integer)
    amount = db.Column(db.Float)
    invoice = db.relationship('Invoice', backref=db.backref('invoice_medicines', cascade="all, delete-orphan"))
    medicine = db.relationship('Medicine')

    def __init__(self, invoice_id, medicine_id, qty, amount):
        self.invoice_id = invoice_id
        self.medicine_id = medicine_id
        self.qty = qty
        self.amount = amount
