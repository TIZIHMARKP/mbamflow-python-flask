
import uuid
from datetime import datetime, timezone
from app.extensions import db

def gen_uuid() -> str:
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class User(db.Model):
    __tablename__ = 'users'

    uid = db.Column(db.String(36), primary_key = True, default = gen_uuid)

    firstname = db.Column(db.String(50), nullable = False)
    lastname = db.Column(db.String(50), nullable = False)
    email = db.Column(db.String(120), unique = True, nullable = False, index = True)

    password_hash = db.Column(db.String(255), nullable = False)
    tag = db.Column(db.String(30), unique = True, nullable = False, index = True)

    gender = db.Column(db.String(10))
    dob = db.Column(db.Date)
    tel = db.Column(db.String(20))

    created_at = db.Column(db.DateTime(timezone = True), default = utc_now)
    updated_at = db.Column(db.DateTime(timezone = True), default = utc_now, onupdate = utc_now)

    # relations
    accounts = db.relationship("Account", back_populates = "owner", cascade='all, delete-orphan')

    card = db.relationship("Card", back_populates = 'owner', uselist = False, cascade = "all, delete-orphan")

    transactions = db.relationship('Transaction', back_populates = "owner", cascade = 'all, delete-orphan')

    def __repr__(self):
        return f'<User {self.tag}'


