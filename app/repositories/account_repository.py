
from app.extensions import db
from app.models.account import Account

import random
import string

def get_accounts_by_user(owner_uid: str):
    
    return Account.query.filter_by( # all accounts belongx to a user
        owner_uid = owner_uid
    ).order_by(
        Account.created_at
    ).all()


def get_account_by_currency(owner_uid: str, currency: str):
    
    return Account.query.filter_by( # checkx if the user already has an account in this currency
        owner_uid = owner_uid, 
        currency = currency
    ).first()


def get_account_by_number(account_number: str):

    return Account.query.filter_by(
        account_number = account_number
    ).first()

def generate_account_number(): # random 10 digit
    
    return ''.join(random.choices(string.digits, k = 10))


def create_account(owner_uid, currency, account_name, account_number, label = None):

    new_account = Account(
        owner_uid = owner_uid,
        currency = currency,
        account_name = account_name,
        account_number = account_number,
        label = label,
        balance_minor = 0  # starts at 0, bonus of 1000 added by the service logic
    )

    db.session.add(new_account)
    db.session.flush() # sendx the INSERT to the db, so we get the UID, no commit yet

    return new_account


def get_accounts_for_transfer(account_ids: list):

    sorted_ids = sorted(account_ids)

    accounts = Account.query.filter(
        Account.uid.in_(sorted_ids)
    ).order_by(
        Account.uid
    ).with_for_update().all()

    return {acc.uid: acc for acc in accounts}


def get_by_user_and_currency(user_uid: str, currency: str):

    return Account.query.filter_by(
        owner_uid = user_uid,
        currency = currency
    ).first()

def get_by_account_number(account_number: str):

    return Account.query.filter_by(
        account_number = account_number
    ).first()

def get_accounts_for_transfer(uids: list):

    accounts = Account.query.filter(Account.uid.in_(uids)).all()    # acounts with uids in the list

    accounts_by_uid = {}
    for acc in accounts:
        accounts_by_uid[acc.uid] = acc

    return accounts_by_uid

