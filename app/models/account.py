
from app.extensions import db
from app.models.user import gen_uuid, utc_now

class Account(db.Model):
    __tablename__ = 'accounts'
    __table_args__ = (
        db.UniqueConstraint("owner_uid", "currency", name = "uq_user_currency"),
        db.CheckConstraint("balance_minor >= 0", name = "ck_balance_non_negative"),
    )

    uid = db.Column(db.String(36), primary_key = True, default = gen_uuid)
    owner_uid = db.Column(db.String(36), db.ForeignKey("users.uid"), nullable = False, index = True)

    currency = db.Column(db.String(3), nullable = False)          # xaf, usd, eur......
    account_number = db.Column(db.String(10), unique = True, nullable = False, index = True)
    account_name = db.Column(db.String(100), nullable = False)

    label = db.Column(db.String(50))
    balance_minor = db.Column(db.BigInteger, nullable = False, default = 0)  # cents

    created_at = db.Column(db.DateTime(timezone = True), default = utc_now)
    updated_at = db.Column(db.DateTime(timezone = True), default = utc_now, onupdate = utc_now)

    owner = db.relationship("User", back_populates = 'accounts')
    sent_transactions = db.relationship(
        'Transaction', foreign_keys = 'Transaction.from_account_uid', back_populates = "from_account"
    )
    received_transactions = db.relationship(
        "Transaction", foreign_keys = "Transaction.to_account_uid", back_populates = "to_account"
    )

    def __repr__(self):
        return f"<Account {self.currency} {self.account_number}>"


