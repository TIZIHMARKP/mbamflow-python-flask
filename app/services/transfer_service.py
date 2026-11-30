
from decimal import Decimal, ROUND_HALF_UP

from app.extensions import db
from app.models.transaction import Transaction
# from app.models.account import Account
from app.repositories import account_repository

from app.clients.exchange_rate_client import fx_client
from app.errors import AppError, InsufficientFundsError, NotFoundError

def execute_transfer(user_uid: str, recipient_account_number: str, from_currency: str, amount_minor: int, idempotency_key: str):

    existing_tx = Transaction.query.filter_by(idempotency_key = idempotency_key).first()
    if existing_tx:
        return existing_tx

    if amount_minor <= 0:
        raise AppError("your account balance must be greater than zero")
    
    sender_account = account_repository.get_by_user_and_currency(user_uid, from_currency)

    if not sender_account:
        raise NotFoundError(f'you do not have a {from_currency} account to send from')

    receiver_account = account_repository.get_by_account_number(recipient_account_number)

    if not receiver_account:
        raise NotFoundError(f'recipient account not found')

    if sender_account.uid == receiver_account.uid:
        raise AppError("you cannot transfer to the same account")

    if sender_account.owner_uid == receiver_account.owner_uid:
        raise AppError('you cannot transfer to your own account, please use the currency conversion endpoint')

    if not receiver_account:
        raise NotFoundError("recipient account not found")

    if sender_account.uid == receiver_account.uid:
        raise AppError("you cannot transfer to the same account")

    fee_percentage = Decimal('0.01')
    fee_minor = int((Decimal(amount_minor) * fee_percentage).quantize(
            Decimal('1'), 
            rounding = ROUND_HALF_UP
        )
    )

    if fee_minor < 1:
        fee_minor = 1  # miniumum fee of 1 cent

    total_required = amount_minor + fee_minor


    if sender_account.balance_minor < total_required:
        raise InsufficientFundsError("insufficient account balance, ensure to have more than the amount to send in your wallet account")

    
    # exchange rate calculation
    rate = fx_client.get_rate(sender_account.currency, receiver_account.currency)

    target_amount = int(
        (Decimal(amount_minor) * rate).quantize(
            Decimal("1"), 
            rounding = ROUND_HALF_UP
        )
    )

    try:
        # sender & receiver update balances 
        sender_account.balance_minor -= total_required
        receiver_account.balance_minor += target_amount

        # rransaction record
        tx = Transaction(
            owner_uid = user_uid, # person who initiated the transfer
            type = "TRANSFER",
            status = "COMPLETED",

            from_account_uid = sender_account.uid,
            to_account_uid = receiver_account.uid,
            source_amount_minor = amount_minor,
            source_currency = sender_account.currency,
            target_amount_minor = target_amount,
            target_currency = receiver_account.currency,

            exchange_rate = rate,
            fee_minor = fee_minor,
            idempotency_key = idempotency_key,
            description = f'Transfer to {receiver_account.account_name}'
        )

        db.session.add(tx)
        db.session.commit()

        return tx

    except Exception:

        db.session.rollback() 
        raise


    
    

    

    pass


