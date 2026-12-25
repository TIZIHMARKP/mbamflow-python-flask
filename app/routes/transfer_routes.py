
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas.transfer_schema import TransferRequestSchema
from app.services import transfer_service
from app.models.account import Account
from app.errors import AppError
from app.extensions import limiter

transfers_bp = Blueprint("transfers", __name__, url_prefix = '/api/v1/transfers')

@transfers_bp.post('/')
@jwt_required()
@limiter.limit('5 per minute')
def create_transfer():

    user_uid = get_jwt_identity()
    
    
    idempotency_key = request.headers.get("Idempotency-Key")    # to prevent double charging
    if not idempotency_key:
        return jsonify({
            "error": "bad_request", 
            "message": "idempotency Key header is needed"
        }), 400

    
    schema = TransferRequestSchema()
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
        tx = transfer_service.execute_transfer(
            user_uid = user_uid,

            recipient_account_number = data['recipient_account_number'],
            from_currency = data['from_currency'],
            amount_minor = data['amount_minor'],

            idempotency_key = idempotency_key
        )

        sender_account = Account.query.get(tx.from_account_uid)
        
        return jsonify({
            "message": "successful transfer",
            "receipt": {
                "transaction_id": tx.uid,
                "type": tx.type,
                "status": tx.status,
                "created_at": tx.created_at.isoformat() if tx.created_at else None,

                "source": {
                    "amount": tx.source_amount_minor / 100,
                    "currency": tx.source_currency,
                    "new_balance": sender_account.balance_minor / 100,
                },

                "target":{
                    "amount": tx.target_amount_minor / 100,
                    "currency": tx.target_currency,
                    "reciever_account": data['recipient_account_number']
                },

                "txfee": tx.fee_minor / 100,
                "exchange_rate": float(tx.exchange_rate),
                "description": tx.description

            }
        }), 201

    except AppError as e:
        return jsonify({
            "error": e.code, 
            "message": str(e)
        }), e.status_code

    pass


