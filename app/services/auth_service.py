
from app.repositories import user_repository
from app.utils.security import hash_password, check_password, generate_tag
from app.errors import AppError, ConflictError
from app.extensions import db
from app.utils.token_blocklist import revoke_token

from flask_jwt_extended import create_access_token

def register_user(data: dict):

    if user_repository.get_user_by_email(data['email']):
        raise ConflictError('a user with this email already exists')

    tag = generate_tag(data['firstname'])  # unique tag
    # assuming tags are unique for now, since it's a demo project and not yet real
    if user_repository.get_user_by_tag(tag):
        tag = f"{tag}_{db.func.random()}" # fallback

    hashed_pw = hash_password(data['password'])

    new_user = user_repository.create_user(
        firstname = data['firstname'],
        lastname = data['lastname'],
        email = data['email'],
        password_hash = hashed_pw,
        tag = tag,
        tel = data.get('tel'),
        gender = data.get('gender'),
        dob = data.get('dob')
    )

    return new_user

def login_user(email: str, password: str):

    user = user_repository.get_user_by_email(email)

    if not user:
        raise AppError("Invalid email or password", status_code = 401)

    if not check_password(password, user.password_hash):
        raise AppError('Invalid email or password', status_code = 401)  # security practice: 'invalid email or password' everywhere

    access_token = create_access_token(identity = user.uid)

    return user, access_token


def logout_user(jti):
    revoke_token(jti)
    return True
