from utils import db


class Invoice(db.Model):
    __tablename__ = 'invoices'
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    number = db.Column(db.Integer, unique=True, nullable=False)
    date = db.Column(db.String)
    doctor = db.Column(db.String)
    state = db.Column(db.String)
    amount_words = db.Column(db.String)
    net_total = db.Column(db.Float)
    subtotal = db.Column(db.Float)
    discount = db.Column(db.Float)

    def __init__(self,number,date,doctor,state,amount_words,net_total,subtotal,discount):
        self.number = number
        self.date = date
        self.doctor = doctor
        self.state = state
        self.amount_words = amount_words
        self.net_total=net_total
        self.subtotal = subtotal
        self.discount= discount

