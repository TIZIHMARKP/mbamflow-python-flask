
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas.account_schema import CreateAccountSchema
from app.services import account_service
from app.repositories import account_repository
from app.errors import AppError

accounts_bp = Blueprint("accounts", __name__, url_prefix="/api/v1/accounts")

@accounts_bp.post("/")
@jwt_required()
def create_account():

    user_uid = get_jwt_identity()

    schema = CreateAccountSchema()  # input validation

    try:
        data = schema.load(request.get_json() or {})

    except ValidationError as err:

        return jsonify({
            "error": "validation_error", 
            "details": err.messages
        }), 400


    try:
        new_account = account_service.create_new_account(
            user_uid = user_uid,
            currency = data['currency'],
            account_name = data['account_name'],
            label = data.get('label')
        )

        return jsonify({
            "message": "successfully created account ",

            "account_uid": new_account.uid,
            "currency": new_account.currency,
            "account_number": new_account.account_number,
            "balance": new_account.balance_minor / 100    # major for display

        }), 201

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)

        }), e.status_code


@accounts_bp.get("/")
@jwt_required()
def get_my_accounts():

    user_uid = get_jwt_identity()
    accounts = account_repository.get_accounts_by_user(user_uid)
    
    result = []

    for acc in accounts:
        result.append({
            "account_uid": acc.uid,
            "currency": acc.currency,
            "account_number": acc.account_number,
            "balance": acc.balance_minor / 100
        })

    return jsonify({
        "accounts": result
    }), 200
    

    
    
