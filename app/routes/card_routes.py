
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services import card_service
from app.repositories import card_repository
from app.errors import AppError

card_bp = Blueprint("card", __name__, url_prefix = '/api/v1/card')

@card_bp.post('/create')
@jwt_required()
def create_card():
    user_uid = get_jwt_identity()
    
    amount_str = request.args.get('amount')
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

    try:
        card, raw_card_number, raw_cvv = card_service.create_card(user_uid, amount_minor)
        
        return jsonify({
            "message": "Card created successfully",
            "card_details": {
                "card_number": raw_card_number,
                "cvv": raw_cvv,
                "expiry": card.expires_at.strftime("%m/%y"),
                "last4": card.last4,
                "balance": card.balance_minor / 100,
                "note": "Please save these details, it will not be shown again"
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
