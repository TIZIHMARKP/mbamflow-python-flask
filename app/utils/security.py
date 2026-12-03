import bcrypt
import random
import string

def hash_password(password: str) -> str:

    password_bytes = password.encode('utf-8') # converting string to bytes
    salt = bcrypt.gensalt()

    hashed = bcrypt.hashpw(password_bytes, salt)

    return hashed.decode('utf-8')  # hashing n returning as string

def check_password(password: str, hashed_password: str) -> bool:   # to know if plain password matches that in db
    password_bytes = password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')

    return bcrypt.checkpw(password_bytes, hashed_bytes)

def generate_tag(firstname: str) -> str:

    random_numbers = ''.join(random.choices(string.digits, k = 4))

    return f"{firstname.lower()}_{random_numbers}" # tag like: tizih_2371


def hash_string(text: str) -> str:

    return bcrypt.hashpw(
        text.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')
