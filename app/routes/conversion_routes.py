
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas.conversion_schema import ConversionRequestSchema
from app.services import conversion_service
from app.clients.exchange_rate_client import fx_client
from app.models.account import Account
from app.errors import AppError
from app.extensions import limiter


convert_bp = Blueprint("convert", __name__, url_prefix = '/api/v1/accounts')


#  exchange Rates Endpoint
@convert_bp.get('/rates')
@jwt_required()
def get_exchange_rates():

    try:
        rates = fx_client.get_all_rates()
        return jsonify(rates), 200
    
    except AppError as e:
        return jsonify({
            "error": e.code, "message": str(e)
        }), e.status_code


# currency convert endpoint
@convert_bp.post('/convert')
@jwt_required()
@limiter.limit('5 per minute')
def convert_currency():

    user_uid = get_jwt_identity()
    
    idempotency_key = request.headers.get("Idempotency-Key")
    if not idempotency_key:
        return jsonify({
            "error": "bad_request", 
            "message": "idempotency Key header is needed"
        }), 400

    schema = ConversionRequestSchema()

    try:

        data = schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({
            "error": "validation error", 
            "details": err.messages
        }), 400

    try:
        tx = conversion_service.convert_currency(  
            user_uid = user_uid,
            from_currency = data['from_currency'],
            to_currency = data['to_currency'],
            amount_minor = data['amount_minor'],
            idempotency_key = idempotency_key
        )
        
        sender_account = Account.query.get(tx.from_account_uid)
        
        
        return jsonify({
            "message": "successful conversion",
            "receipt": {
                "transaction_id": tx.uid,
                "type": tx.type,
                "status": tx.status,
                "created_at": tx.created_at.isoformat() if tx.created_at else None,
                "description": tx.description,

                "exchange_rate": float(tx.exchange_rate),
                "txfee": tx.fee_minor / 100,

                "source": {
                    "amount": tx.source_amount_minor / 100,
                    "currency": tx.source_currency,
                    "new_balance": sender_account.balance_minor / 100
                },

                "target": {
                    "amount": tx.target_amount_minor / 100,
                    "currency": tx.target_currency
                }
            }
        }), 201

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code
    

