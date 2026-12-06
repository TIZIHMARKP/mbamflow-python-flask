
from app.repositories import transaction_repository
from app.errors import NotFoundError


def get_user_history(user_uid: str):

    return transaction_repository.get_user_transactions(user_uid)


def get_account_history(user_uid: str, account_uid: str):

    transactions = transaction_repository.get_account_transactions(user_uid, account_uid)
    if transactions is None:
        raise NotFoundError("account not found")
    
    return transactions


def get_card_history(user_uid: str, card_uid: str):

    transactions = transaction_repository.get_card_transactions(user_uid, card_uid)
    if transactions is None:
        raise NotFoundError('card not found')
    
    return transactions


