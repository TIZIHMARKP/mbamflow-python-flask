
from app.models.card import Card
from app.extensions import db

def create_card(user_uid, funding_account_uid, card_holder, last4, encrypted_card_number, pin_hash, encrypted_cvv, balance_minor, expires_at):

    new_card = Card(
        owner_uid = user_uid,
        funding_account_uid = funding_account_uid,
        card_holder = card_holder,

        last4 = last4,
        encrypted_card_number = encrypted_card_number,
        pin_hash = pin_hash,
        encrypted_cvv = encrypted_cvv,
        
        balance_minor = balance_minor,
        expires_at = expires_at
    )

    return new_card


def get_card_by_user(user_uid: str):

    return Card.query.filter_by(
        owner_uid = user_uid,
        is_active = True           # returns active cards
    ).first()


def get_card_by_uid(card_uid: str):

    return Card.query.get(card_uid)


def delete_card(card):
    db.session.delete(card)