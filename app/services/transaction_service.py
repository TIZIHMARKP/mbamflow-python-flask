
from app.repositories import transaction_repository
from app.errors import NotFoundError


def get_user_history(user_uid: str, page: int, size: int):

    return transaction_repository.get_user_transactions(user_uid, page, size)


def get_account_history(user_uid: str, account_uid: str, page: int, size: int):

    transactions = transaction_repository.get_account_transactions(user_uid, account_uid, page, size)
    if transactions is None:
        raise NotFoundError("account not found")
    
    return transactions


def get_card_history(user_uid: str, card_uid: str, page: int, size: int):

    transactions = transaction_repository.get_card_transactions(user_uid, card_uid, page, size)
    if transactions is None:
        raise NotFoundError('card not found')
    
    return transactions


