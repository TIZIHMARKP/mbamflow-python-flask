
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services import transaction_service
from app.errors import AppError

transactions_bp = Blueprint("transactions", __name__, url_prefix = '/api/v1/transactions')


def transaction_format(tx):
    return {
        "transaction_id": tx.uid,
        "type": tx.type,
        "status": tx.status,
        "created_at": tx.created_at.isoformat() if tx.created_at else None,
        "description": tx.description,
        
        "source_amount": (tx.source_amount_minor / 100) if tx.source_amount_minor is not None else None,
        "source_currency": tx.source_currency,
        "target_amount": (tx.target_amount_minor / 100) if tx.target_amount_minor is not None else None,
        "target_currency": tx.target_currency,
        
        "fee": (tx.fee_minor / 100) if tx.fee_minor is not None else 0.0,
        "exchange_rate": float(tx.exchange_rate) if tx.exchange_rate else None,
        
        "from_account_uid": tx.from_account_uid,
        "to_account_uid": tx.to_account_uid,
        "card_uid": tx.card_uid
    }



@transactions_bp.get('/')
@jwt_required()
def get_user_transactions():

    user_uid = get_jwt_identity()

    try:
        transactions = transaction_service.get_user_history(user_uid)

        formatted_transactions = []
        for tx in transactions:
            formatted_transactions.append(transaction_format(tx))

        return jsonify(
            formatted_transactions
        ), 200
    except AppError as e:

        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code


@transactions_bp.get('/a/<account_uid>')
@jwt_required()
def get_account_transactions(account_uid):

    user_uid = get_jwt_identity()
    try:

        transactions = transaction_service.get_account_history(user_uid, account_uid)

        formatted_transactions = []
        for tx in transactions:
            formatted_transactions.append(transaction_format(tx))

        return jsonify(
            formatted_transactions
        ), 200
    except AppError as e:

        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code


@transactions_bp.get('/c/<card_uid>')
@jwt_required()
def get_card_transactions(card_uid):

    user_uid = get_jwt_identity()

    try:
        transactions = transaction_service.get_card_history(user_uid, card_uid)

        formatted_transactions = []
        for tx in transactions:
            formatted_transactions.append(transaction_format(tx))

        return jsonify(
            formatted_transactions
        ), 200
    except AppError as e:

        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code

    