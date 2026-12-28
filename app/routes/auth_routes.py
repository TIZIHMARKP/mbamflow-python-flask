
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from flask_jwt_extended import get_jwt, jwt_required

from app.schemas.auth_schema import RegisterSchema, LoginSchema
from app.services import auth_service
from app.errors import AppError
from app.extensions import limiter

auth_bp = Blueprint('auth', __name__, url_prefix = '/api/v1/auth')

@auth_bp.post('/register')
@limiter.limit('3 per minute')
def register():

    json_data = request.get_json() or {}
    schema = RegisterSchema()

    try:
        data = schema.load(json_data)
    except ValidationError as err:
        return jsonify({
            "error": "validation_error", 
            "details": err.messages
        }), 400

    try:
        new_user = auth_service.register_user(data)
        return jsonify({
            "message": "Success registering user",
            "user": {
                "uid": new_user.uid,
                "firstname": new_user.firstname,
                "lastname": new_user.lastname,
                "email": new_user.email,
                "tag": new_user.tag,
                "tel": new_user.tel,
                "gender": new_user.gender,
                "dob": new_user.dob.isoformat() if new_user.dob else None
            }
        }), 201

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code

@auth_bp.post('/login')
@limiter.limit("3 per minute")   # for demo, in production i will use "3 per 15 minutes" or "5 per hour" or "3 per hour" to prevent brute-force attacks
def login():
    json_data = request.get_json() or {}

    schema = LoginSchema()
    try:
        data = schema.load(json_data)
    except ValidationError as err:
        return jsonify({
            "error": "validation_error",
            "details": err.messages
        }), 400

    try: 
        user, token = auth_service.login_user(data['email'], data['password'])
        return jsonify({
            "message": "Login successful",
            "access_token": token,
            "uid": user.uid
        }), 200

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code


@auth_bp.post('/logout')
@jwt_required()
def logout():
    jti = get_jwt()['jti']
    auth_service.logout_user(jti)
    return jsonify({
        "message": "successfully logged out"
    }), 200


# === TODO =======
# Email verification during registration and login

