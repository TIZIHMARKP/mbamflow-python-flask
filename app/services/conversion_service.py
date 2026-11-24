
from decimal import Decimal, ROUND_HALF_UP

from app.extensions import db
from app.models.transaction import Transaction
from app.models.account import Account
from app.clients.exchange_rate_client import fx_client
from app.errors import AppError, InsufficientFundsError, NotFoundError


def execute_conversion(user_uid: str, from_currency: str, to_currency: str, amount_minor: int, idempotency_key: str):

    existing_tx = Transaction.query.filter_by(
        idempotency_key = idempotency_key
    ).first()

    if existing_tx:
        return existing_tx

    if amount_minor <= 0:
        raise AppError('your amount must be greater than zero')
        
    if from_currency == to_currency:
        raise AppError("you can't convert to the same currency")


    




