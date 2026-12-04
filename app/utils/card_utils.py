
import random
import string
from datetime import datetime, timedelta

from app.utils.security import hash_string

def generate_card_number():

    prefix = "4"
    middle = ''.join(random.choices(string.digits, k = 14) )
    # suffix = ''.join(random.choices(string.digits, k = 4) )
    partial_number = prefix + middle

    def calculate_luhn(card_number):   # applyx the Luhn Algorithm to calculate e 16th check digit
        total_sum = 0
        position = 0

        for digit_text in reversed(card_number):
            digit = int(digit_text)

            if position % 2 == 0:
                digit *= 2

                if digit > 9:
                    digit = digit - 9
     
            total_sum = total_sum + digit
            position = position + 1

        remainder = total_sum % 10
        check_digit = (10 - remainder) % 10
        
        return str(check_digit)

    check_digit = calculate_luhn(partial_number)
    return partial_number + check_digit


def generate_cvv():

    return f'{random.randint(100, 999)}'

def generate_expiry_date():

    now = datetime.utcnow()
    expiry = now + timedelta(days = 3 * 365)

    return expiry

def generate_card_holder_name(user):

    return f'{user.firstname.upper()} {user.lastname.upper()}'


