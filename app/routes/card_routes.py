
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas.card_scehma import CreateCardSchema, CardCreditSchema, CardDebitSchema
from app.services import card_service
from app.repositories import card_repository, account_repository
from app.utils.encryption import decrypt_text
from app.errors import AppError
from app.extensions import limiter

card_bp = Blueprint("card", __name__, url_prefix = '/api/v1/card')

@card_bp.post('/create')
@jwt_required()
def create_card():
    user_uid = get_jwt_identity()
    
    amount_str = request.args.get('amount')  # amount from url
    if not amount_str:
        return jsonify({
            "error": "bad_request", 
            "message": "amount is required in the query parameter"
        }), 400
    
    try:
        
        amount_float = float(amount_str)
        amount_minor = int(amount_float * 100)  # convertx back to minor units
    except ValueError:
        return jsonify({
            "error": "bad request", 
            "message": "amount must be a valid number"
        }), 400

    schema = CreateCardSchema()
    try:
        data = schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({
            "error": "validation error", 
            "details": err.messages
        }), 422
    
    try:
        
        card, raw_card_number, raw_cvv = card_service.create_card(
            user_uid = user_uid, 
            amount_minor = amount_minor,
            pin = data['pin']
        )  # passx the pin to the service
        
        return jsonify({
            "message": "Success creating card",
            "card_details": {
                "card_number": raw_card_number,
                "cvv": raw_cvv,
                "expiry": card.expires_at.strftime("%m/%y"),
                "last4": card.last4,
                "balance": card.balance_minor / 100,
                "note": "Please save your card details and never share your PIN with anyone"
            }
        }), 201

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code

@card_bp.get('/')
@jwt_required()
def get_card():
    user_uid = get_jwt_identity()
    card = card_repository.get_card_by_user(user_uid)
    
    if not card:
        return jsonify({
            "error": "not found", 
            "message": "you do not have a card"
        }), 404

    return jsonify({
        "card_holder": card.card_holder,
        "last4": card.last4,
        "expiry": card.expires_at.strftime("%m/%y"),
        "balance": card.balance_minor / 100
    }), 200


@card_bp.get('/details')
@jwt_required()
def reveal_card_details():
    user_uid = get_jwt_identity()
    card = card_repository.get_card_by_user(user_uid)
    
    if not card:
        return jsonify({
            "error": "not_found", 
            "message": "you do not have a card"
        }), 404

    
    full_card_number = decrypt_text(card.encrypted_card_number)
    cvv = decrypt_text(card.encrypted_cvv)

    return jsonify({
        "card_holder": card.card_holder,
        "card_number": full_card_number,
        "cvv": cvv,
        "expiry": card.expires_at.strftime("%m/%y"),
        "balance": card.balance_minor / 100
    }), 200



@card_bp.post('/credit')
@jwt_required()
def credit_card():
    user_uid = get_jwt_identity()

    idempotency_key = request.headers.get("Idempotency-Key")
    if not idempotency_key:
        return jsonify({
            "error": "bad_request", 
            "message": "Idempotency Key header is rquired"
        }), 400
    
    schema = CardCreditSchema()

    try:
        data = schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({
            "error": "validation error", 
            "details": err.messages
        }), 400

    try:
        card, tx = card_service.credit_card(
            user_uid, 
            data['amount_minor'],
            idempotency_key = idempotency_key
        )

        usd_account = account_repository.get_by_user_and_currency(user_uid, "USD")   # fetchx the user updated USD balance
        
        return jsonify({
            "message": "success funding card",
            "receipt": {
                "transaction_id": tx.uid,
                "type": tx.type,
                "status": tx.status,
                "created_at": tx.created_at.isoformat() if tx.created_at else None,

                "card": {
                    "last4": card.last4,
                    "card_holder": card.card_holder,
                    "new_balance": card.balance_minor / 100
                },

                "source_wallet": {
                    "amount": tx.source_amount_minor / 100,
                    "currency": tx.source_currency,
                    "new_balance": usd_account.balance_minor / 100
                }
            },

        }), 200
    
    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code


@card_bp.post('/debit')
@jwt_required()
@limiter.limit('3 per minute')    # limiting pin verification sensitive info
def debit_card():
    user_uid = get_jwt_identity()

    idempotency_key = request.headers.get("Idempotency-key")
    if not idempotency_key:
        return jsonify({
            "error": "bad_request",
            "message": "idempotency key header is required"
        }), 400
    
    schema = CardDebitSchema()
    try:
        data = schema.load(
            request.get_json() or {}
        )

    except ValidationError as err:
        return jsonify({
            "error": "validation error", 
            "details": err.messages
        }), 400

    try:
        card, tx = card_service.debit_card(
            user_uid = user_uid, 
            amount_minor = data['amount_minor'],
            raw_pin = data['pin'],
            idempotency_key = idempotency_key
        )

        usd_account = account_repository.get_by_user_and_currency(user_uid, "USD")
        
        return jsonify({
            "message": "payment succesful",
            "receipt": {
                "transaction_id": tx.uid,
                "type": tx.type,
                "status": tx.status,
                "created_at": tx.created_at.isoformat() if tx.created_at else None,

                "card": {
                    "last4": card.last4,
                    "card_holder": card.card_holder,
                    "new_balance": card.balance_minor / 100
                },

                "settled_to_wallet": {
                    "amount": tx.source_amount_minor / 100,
                    "currency": tx.source_currency,
                    "new_balance": usd_account.balance_minor / 100
                }
            },
        }), 200
    
    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code


@card_bp.delete('/delete')
@jwt_required()
def delete_card():
    user_uid = get_jwt_identity()
    
    try:
        refund_amount = card_service.delete_card(user_uid)
        
        return jsonify({
            "message": "success deleting card",
            "refund": {
                "amount": refund_amount / 100,
                "currency": "USD",
                "status": "sent to USD wallet"
            }
        }), 200

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code
    