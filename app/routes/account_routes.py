
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from datetime import datetime

from app.schemas.account_schema import CreateAccountSchema
from app.services import account_service
from app.repositories import account_repository
from app.errors import AppError
from app.utils.currency_data import get_currency_info

accounts_bp = Blueprint("accounts", __name__, url_prefix = "/api/v1/accounts")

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

        currency_info = get_currency_info(new_account.currency)

        return jsonify({
            "message": "successfully created account ",

            "accountID": new_account.uid,
            "currency": new_account.currency,
            'code': new_account.currency,

            "accountName": new_account.account_name,
            "account_number": new_account.account_number,
            "balance": new_account.balance_minor / 100,    # major for display
            "symbol": currency_info['symbol'],
            'label': currency_info['name'],
            "createdAt": new_account.created_at.isoformat() if new_account.created_at else None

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
        currency_info = get_currency_info(acc.currency)

        updated_at_str = acc.updated_at.isoformat() if acc.updated_at else None
        created_at_str = acc.created_at.isoformat() if acc.created_at else None

        result.append({
            "accountId": acc.uid,
            "balance": acc.balance_minor / 100,

            "accountName": acc.account_name,
            "accountNumber": acc.account_number,
            "currency": acc.currency,
            "code": acc.currency,

            "label": currency_info["name"],
            "symbol": currency_info['symbol'],
            'updatedAt': updated_at_str,
            'createdAt': created_at_str
        })

    return jsonify({
        "accounts": result
    }), 200
    

    
    
