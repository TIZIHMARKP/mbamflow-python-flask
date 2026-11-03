
from app.repositories import account_repository
from app.extensions import db
from app.models.transaction import Transaction
from app.errors import AppError, ConflictError

from flask import current_app


def create_new_account(user_uid: str, currency: str, account_name: str, label: str = None):

    existing_account = account_repository.get_account_by_currency(user_uid, currency)

    if existing_account:
        raise ConflictError(f'You already have a {currency} account')

    account_number = account_repository.generate_account_number() # unique, i hv not loop to check if it's unique coz this is for demo, i hv just assumed it's unique

    try:
        new_account = account_repository.create_account(
            owner_uid = user_uid,
            currency = currency,
            account_name = account_name,
            account_number = account_number,
            label = label
        )

        bonus_minor = current_app.config["WELCOME_BONUS_MINOR"]

        new_account.balance_minor += bonus_minor

        bonus_tx = Transaction(    # transaction for welcome bonus
            owner_uid = user_uid,
            type = "WELCOME_BONUS",
            status = "COMPLETED",
            to_account_uid = new_account.uid,
            source_amount_minor = bonus_minor,
            source_currency = currency,
            target_amount_minor = bonus_minor,
            target_currency = currency,
            description = f"welcome bonus for {currency} account"
        )

        db.session.add(bonus_tx)

        db.session.commit()
        return new_account

    except Exception:

        db.session.rollback() # if anythx fails then we undo everythx
        raise

