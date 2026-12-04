
import base64
from cryptography.fernet import Fernet
from flask import current_app

# handling AES 256 encryption and decryption

def get_cipher():

    key_string = current_app.config['CARD_ENCRYPTION_KEY']

    if not key_string:
        key_string = "Zx8fB3n1M4k7J2p9L5q8R3t6Y1w4X7z0A3c6E9g2I5k="  # dev mode only

    return Fernet(key_string.encode())


def encrypt_text(text: str) -> str:

    cipher = get_cipher()
    encrypted_bytes = cipher.encrypt(text.encode())   # encrypted card details to store in DB

    return encrypted_bytes.decode('utf-8')


def decrypt_text(encrypted_text: str) -> str:

    cipher = get_cipher()
    decrypted_bytes = cipher.decrypt(encrypted_text.encode()) # convertx back to normal string

    return decrypted_bytes.decode('utf-8')


