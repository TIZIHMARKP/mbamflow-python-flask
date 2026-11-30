from app.extensions import db
from app.models.user import User

def get_user_by_email(email: str):

    return User.query.filter_by(email = email).first() # SELECT * FROM users WHERE email = email LIMIT 1

def get_user_by_tag(tag: str):

    return User.query.filter_by(tag = tag).first()

def get_user_by_uid(uid: str):

    return User.query.filter_by(uid = uid).first()

def create_user(firstname, lastname, email, password_hash, tag, tel, gender, dob):

    new_user = User(
        firstname = firstname,
        lastname = lastname,
        email = email,
        password_hash = password_hash,
        tag = tag,
        tel = tel,
        gender = gender,
        dob = dob
    )

    db.session.add(new_user)
    db.session.commit()
    
    return new_user



