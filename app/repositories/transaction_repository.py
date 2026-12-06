
from app.models.transaction import Transaction
from app.models.account import Account
from app.models.card import Card


def get_user_transactions(user_uid: str, page: int, size: int):
    
    return Transaction.query.filter_by(  # newest transaction frist
        owner_uid = user_uid
    ).order_by(
        Transaction.created_at.desc()
    ).paginate(
        page = page,
        per_page = size,
        error_out = False
    )


def get_account_transactions(user_uid: str, account_uid: str, page: int, size: int):
    
    account = Account.query.filter_by(uid = account_uid, owner_uid = user_uid).first()
    if not account:
        return None 

    return Transaction.query.filter(    # sender or receiver transactions
        Transaction.owner_uid == user_uid,
        (Transaction.from_account_uid == account_uid) | (Transaction.to_account_uid == account_uid)
    ).order_by(
        Transaction.created_at.desc()
    ).paginate(
        page = page,
        per_page = size,
        error_out = False
    )


def get_card_transactions(user_uid: str, card_uid: str, page: int, size: int):
    
    card = Card.query.filter_by(uid = card_uid, owner_uid = user_uid).first()
    if not card:
        return None

    return Transaction.query.filter_by(
        owner_uid = user_uid,
        card_uid = card_uid
    ).order_by(
        Transaction.created_at.desc()
    ).paginate(
        page = page,
        per_page = size,
        error_out = False   # empty list for page not found
    )

