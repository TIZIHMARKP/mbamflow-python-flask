
from app.extensions import db
from app.models.user import gen_uuid, utc_now

class Card(db.Model):
    __tablename__ = 'cards'

    uid = db.Column(db.String(36), primary_key = True, default = gen_uuid)
    owner_uid = db.Column(db.String(36), db.ForeignKey("users.uid"), nullable = False)  # user can have more than one card if only they delete the first card and create another card again, no more unique = True
    funding_account_uid = db.Column(db.String(36), db.ForeignKey("accounts.uid"), nullable = False)

    card_holder = db.Column(db.String(100), nullable = False)
    last4 = db.Column(db.String(4), nullable = False)
    # number_fingerprint = db.Column(db.String(255), nullable = False)  # hash of full number
    encrypted_card_number = db.Column(db.String(255), nullable = False) 
    encrypted_cvv = db.Column(db.String(255), nullable = False)

    pin_hash = db.Column(db.String(255), nullable = False)            # bcrypt hash

    balance_minor = db.Column(db.BigInteger, nullable = False, default = 0)
    billing_address = db.Column(db.String(255))

    issued_at = db.Column(db.DateTime(timezone = True), default = utc_now)
    expires_at = db.Column(db.DateTime, nullable = False)
    updated_at = db.Column(db.DateTime(timezone = True), default = utc_now, onupdate = utc_now)

    is_active = db.Column(db.Boolean, default = True, nullable = False)

    owner = db.relationship('User', back_populates = "card")
    funding_account = db.relationship('Account')

    def __repr__(self):
        return f'<Card ****{self.last4}>'





