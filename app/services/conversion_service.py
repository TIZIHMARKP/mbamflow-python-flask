
from decimal import Decimal, ROUND_HALF_UP

from app.extensions import db
from app.models.transaction import Transaction
from app.models.account import Account
from app.clients.exchange_rate_client import fx_client
from app.errors import AppError, InsufficientFundsError, NotFoundError


def convert_currency(user_uid: str, from_currency: str, to_currency: str, amount_minor: int, idempotency_key: str):

    existing_tx = Transaction.query.filter_by(
        idempotency_key = idempotency_key
    ).first()

    if existing_tx:
        return existing_tx

    if amount_minor <= 0:
        raise AppError('your amount must be greater than zero')
        
    if from_currency == to_currency:
        raise AppError("you can't convert to the same currency")


    sender_account = Account.query.filter_by(
        owner_uid = user_uid, 
        currency = from_currency
    ).first()

    if not sender_account:
        raise NotFoundError(f"you don't have a {from_currency} account")

    receiver_account = Account.query.filter_by(
        owner_uid = user_uid, 
        currency = to_currency
    ).first()

    if not receiver_account:
        raise NotFoundError(f"you do not have a {to_currency} account, pls create one first")

    fee_percentage = Decimal("0.01")   # fee for conversion
    fee_minor = int( (Decimal(amount_minor) * fee_percentage).quantize(Decimal("1"), 
            rounding = ROUND_HALF_UP)
    )
    
    if fee_minor < 1:
        fee_minor = 1

    total_required = amount_minor + fee_minor
    if sender_account.balance_minor < total_required:
        raise InsufficientFundsError(f"insufficient balance, pls ensure you have atleast {total_required} minor units in your wallet account")

    rate = fx_client.get_rate(from_currency, to_currency)

    target_amount = int((Decimal(amount_minor) * rate).quantize(Decimal("1"), 
            rounding = ROUND_HALF_UP)
    )


    try:
        
        sender_account.balance_minor -= total_required
        receiver_account.balance_minor += target_amount

        # transaction reciept
        tx = Transaction(
            owner_uid = user_uid,
            type = "CONVERSION", 
            status = "COMPLETED",

            from_account_uid = sender_account.uid,
            to_account_uid = receiver_account.uid,

            source_amount_minor = amount_minor,
            source_currency = from_currency,
            target_amount_minor = target_amount,
            target_currency = to_currency,
            
            exchange_rate = rate,
            fee_minor = fee_minor,
            idempotency_key = idempotency_key,
            description = f'conversion from {from_currency} to {to_currency}'
        )

        db.session.add(tx)
        db.session.commit()
        return tx

    except Exception:
        db.session.rollback()
        raise




