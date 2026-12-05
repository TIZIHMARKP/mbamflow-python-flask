
from decimal import Decimal

from app.extensions import db
from app.models.transaction import Transaction
from app.repositories import account_repository, card_repository, user_repository
from app.utils import card_utils
from app.utils.security import hash_string, check_password
from app.utils.encryption import encrypt_text
from app.errors import AppError, InsufficientFundsError, NotFoundError


def create_card(user_uid, amount_minor, pin):
    
    if amount_minor < 1000:
        raise AppError("the minimum amount to fund card is $10.00")

    
    usd_account = account_repository.get_by_user_and_currency(user_uid, 'USD')
    if not usd_account:
        raise NotFoundError("you must have a USD account to create a card")


    existing_card = card_repository.get_card_by_user(user_uid)
    if existing_card:
        raise AppError('you already have a card')

    
    if usd_account.balance_minor < amount_minor:
        raise InsufficientFundsError('insufficient USD balance to fund card')

    user = user_repository.get_user_by_uid(user_uid)
    card_holder_name = f'{user.firstname.upper()} {user.lastname.upper()}'

    try:
        
        usd_account.balance_minor -= amount_minor # deducting the user USD account

        
        raw_card_number = card_utils.generate_card_number()
        raw_cvv = card_utils.generate_cvv()
         
        # raw_pin = "1234"   # demo pin, 
        
        
        new_card = card_repository.create_card(
            user_uid = user_uid,

            funding_account_uid = usd_account.uid,

            card_holder = card_holder_name,
            last4 = raw_card_number[-4:],

            encrypted_card_number = encrypt_text(raw_card_number),
            encrypted_cvv = encrypt_text(raw_cvv),

            pin_hash = hash_string(pin),

            balance_minor = amount_minor,
            expires_at = card_utils.generate_expiry_date()
        )

        db.session.add(new_card)

        
        tx = Transaction(                # transaction Record
            owner_uid = user_uid,
            type = "CARD_FUNDING",
            status = "COMPLETED",

            from_account_uid = usd_account.uid,
            source_amount_minor = amount_minor,
            source_currency = "USD",

            card_uid = new_card.uid,
            description = "initial card funding"
        )

        db.session.add(tx)
        
        db.session.commit()

        
        return new_card, raw_card_number, raw_cvv  # returned user raw details just once so that the user can see them

    except Exception:
        db.session.rollback()
        raise


def credit_card(user_uid, amount_minor, idempotency_key):

    card = card_repository.get_card_by_user(user_uid)
    if not card:
        raise NotFoundError("you do not have a card")

    usd_account = account_repository.get_by_user_and_currency(user_uid, "USD")
    if not usd_account:
        raise NotFoundError("you must have a USD account to fund your card")

    if usd_account.balance_minor < amount_minor:
        raise InsufficientFundsError("insufficient USD balance")

    existing_tx = Transaction.query.filter_by(
        idempotency_key = idempotency_key
    ).first()

    if existing_tx:
        card = card_repository.get_card_by_user(user_uid)
        return card, existing_tx

    try:
        usd_account.balance_minor -= amount_minor # adding to card and deducting from USD wallet
        card.balance_minor += amount_minor

        tx = Transaction(
            owner_uid = user_uid,
            type = "CARD_CREDIT",
            status = "COMPLETED",

            from_account_uid = usd_account.uid,
            source_amount_minor = amount_minor,
            source_currency = "USD",

            card_uid = card.uid,
            idempotency_key = idempotency_key,
            description = "card top up from USD wallet"
        )

        db.session.add(tx)
        db.session.commit()

        return card, tx

    except Exception:
        db.session.rollback()
        raise


def debit_card(user_uid, amount_minor, raw_pin, idempotency_key):

    card = card_repository.get_card_by_user(user_uid)
    if not card:
        raise NotFoundError("you do not have a card")

    if not check_password(raw_pin, card.pin_hash):
        raise AppError(
            "Wrong PIN",
            status_code = 401
        )

    if card.balance_minor < amount_minor:
        raise InsufficientFundsError("insufficient card balance")

    existing_tx = Transaction.query.filter_by(
        idempotency_key = idempotency_key
    ).first()

    if existing_tx:
        card = card_repository.get_card_by_user(user_uid)
        return card, existing_tx

    usd_account = account_repository.get_by_user_and_currency(user_uid, 'USD')
    if not usd_account:    # would not work coz user must 1st hv a USD account to create a card. Just for safety check
        raise NotFoundError('you must hv a USD account')

    try:
        card.balance_minor -= amount_minor
        usd_account.balance_minor += amount_minor    # sendx back the money to the user USD wallet

        tx = Transaction(
            owner_uid = user_uid,
            type = "CARD DEBIT",
            status = "COMPLETED",
            to_account_uid = usd_account.uid,

            card_uid = card.uid,
            source_amount_minor = amount_minor,
            source_currency = "USD", 

            idempotency_key = idempotency_key,
            description = "card payment (sent to USD wallet)"
        )
        db.session.add(tx)
        db.session.commit()

        return card, tx

    except Exception:
        db.session.rollback()
        raise



def delete_card(user_uid: str):

    card = card_repository.get_card_by_user(user_uid)
    if not card:
        raise NotFoundError("you do not have a card to delete")

    usd_account = account_repository.get_by_user_and_currency(user_uid, "USD")
    if not usd_account:
        raise NotFoundError("you must have a USD account to receive the card refund balance")

    try:
        
        refund_amount = card.balance_minor
        if refund_amount > 0:
            
            usd_account.balance_minor += refund_amount
            card.balance_minor = 0

            tx = Transaction(
                owner_uid = user_uid,
                type = "CARD_DELETION",
                status = "COMPLETED",

                to_account_uid = usd_account.uid,
                source_amount_minor = refund_amount,

                source_currency = "USD",
                card_uid = card.uid,
                description = "Card deletion: Refunded the remaining balance to USD wallet"
            )
            db.session.add(tx)

        
        # card_repository.delete_card(card)
        card.is_active = False    # soft delete
        
        db.session.commit()

        return refund_amount

    except Exception:
        db.session.rollback()
        raise

    

    