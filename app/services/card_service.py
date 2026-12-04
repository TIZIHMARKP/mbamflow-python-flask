
from decimal import Decimal

from app.extensions import db
from app.models.transaction import Transaction
from app.repositories import account_repository, card_repository, user_repository
from app.utils import card_utils
from app.utils.security import hash_string
from app.utils.encryption import encrypt_text
from app.errors import AppError, InsufficientFundsError, NotFoundError


def create_card(user_uid, amount_minor):
    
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
         
        raw_pin = "1234"   # demo pin, incase not send in the request this acts as the default pin
        
        
        new_card = card_repository.create_card(
            user_uid = user_uid,

            funding_account_uid = usd_account.uid,

            card_holder = card_holder_name,
            last4 = raw_card_number[-4:],

            encrypted_card_number = encrypt_text(raw_card_number),
            encrypted_cvv = encrypt_text(raw_cvv),

            pin_hash = hash_string(raw_pin),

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

    