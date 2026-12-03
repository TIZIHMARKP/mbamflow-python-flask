
import random
import string
from datetime import datetime, timedelta

from app.utils.security import hash_string

def generate_card_number():

    prefix = "4000"
    middle = ''.join(random.choices(string.digits, k = 8) )
    suffix = ''.join(random.choices(string.digits, k = 4) )

    return f'{prefix}{middle}{suffix}'


def generate_cvv():

    return f'{random.randint(100, 999)}'

def generate_expirty_date():

    now = datetime.utcnow()
    expiry = now + timedelta(days = 3 * 365)

    return expiry

def generate_card_holder_name(user):

    return f'{user.firstname.upper()} {user.lastname.upper()}'


