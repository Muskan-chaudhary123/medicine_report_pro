from utils import db


class Medicine(db.Model):
    __tablename__ = 'medicines'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    hsn_code = db.Column(db.String)
    batch = db.Column(db.String, nullable=False)
    expiry = db.Column(db.String)
    pack_size = db.Column(db.String)
    mrp = db.Column(db.Float)
    purchase_price = db.Column(db.Float)
    selling_price = db.Column(db.Float)


    def __init__(self, name, hsn_code, batch, expiry, pack_size, mrp, purchase_price,selling_price):
        self.name=name
        self.hsn_code= hsn_code
        self.selling_price = selling_price
        self.batch = batch
        self.expiry = expiry
        self.pack_size = pack_size
        self.mrp = mrp
        self.purchase_price = purchase_price


