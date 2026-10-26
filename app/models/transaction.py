
from app.extensions import db
from app.models.user import gen_uuid, utc_now

class Transaction(db.Model):
    __tablename__ = 'transactions'

    uid = db.Column(db.String(36), primary_key = True, default = gen_uuid)
    owner_uid = db.Column(db.String(36), db.ForeignKey("users.uid"), nullable = False, index = True)

    type = db.Column(db.String(30), nullable = False)
    status = db.Column(db.String(20), nullable = False, default = "COMPLETED")  # PENDING, COMPLETED, FAILED

    # account based transactions
    from_account_uid = db.Column(db.String(36), db.ForeignKey("accounts.uid"), nullable = True, index = True)
    to_account_uid   = db.Column(db.String(36), db.ForeignKey("accounts.uid"), nullable = True, index = True)

    # currency snapshot at time of transaction
    source_amount_minor = db.Column(db.BigInteger, nullable = True)
    source_currency = db.Column(db.String(3), nullable = True)
    target_amount_minor = db.Column(db.BigInteger, nullable = True)
    target_currency = db.Column(db.String(3), nullable = True)
    exchange_rate = db.Column(db.Numeric(18, 8), nullable = True)

    # card based transactions
    card_uid = db.Column(db.String(36), db.ForeignKey("cards.uid"), nullable = True, index = True)

    fee_minor = db.Column(db.BigInteger, nullable = False, default = 0)
    description = db.Column(db.String(255))
    idempotency_key = db.Column(db.String(100), unique = True, nullable = True, index = True)

    created_at = db.Column(db.DateTime(timezone = True), default = utc_now, index = True)

    owner = db.relationship('User', back_populates = "transactions")
    from_account = db.relationship(
        "Account", foreign_keys=[from_account_uid], back_populates = 'sent_transactions'
    )
    to_account = db.relationship(
        "Account", foreign_keys=[to_account_uid], back_populates = 'received_transactions'
    )
    card = db.relationship('Card')

    def __repr__(self):
        return f"<Transaction {self.type} {self.status}>"

    




