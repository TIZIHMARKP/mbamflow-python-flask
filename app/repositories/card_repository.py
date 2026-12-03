
from app.models.card import Card


def get_card_by_user(user_uid: str):

    return Card.query.filter_by(
        owner_uid = user_uid
    ).first()

def create_card(user_uid, funding_account_uid, card_holder, last4, number_fingerprint, pin_hash, cvv_hash, balance_minor, expires_at):

    new_card = Card(
        owner_uid = user_uid,
        funding_account_uid = funding_account_uid,
        card_holder = card_holder,

        last4 = last4,
        number_fingerprint = number_fingerprint,
        pin_hash = pin_hash,
        cvv_hash = cvv_hash,
        
        balance_minor = balance_minor,
        expires_at = expires_at
    )

    return new_card

