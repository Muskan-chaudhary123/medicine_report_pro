from utils import db


class Medicine(db.Model):
    __tablename__ = 'medicines'
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    name = db.Column(db.String, nullable=False)
    hsn_code = db.Column(db.String)
    batch = db.Column(db.String, nullable=False)
    expiry = db.Column(db.String)
    pack = db.Column(db.String)
    mrp = db.Column(db.Float)
    purchase_price = db.Column(db.Float)
    rate = db.Column(db.Float)


    def __init__(self, name, hsn_code, batch, expiry, pack, mrp, purchase_price,rate):
        self.name=name
        self.hsn_code= hsn_code
        self.rate = rate
        self.batch = batch
        self.expiry = expiry
        self.pack= pack
        self.mrp = mrp
        self.purchase_price = purchase_price