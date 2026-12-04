from cryptography.fernet import Fernet

from django.conf import settings


def _get_fernet():
    return Fernet(settings.ENCRYPTION_KEY.encode())


def encrypt_token(token):
    return _get_fernet().encrypt(token.encode()).decode()


def decrypt_token(encrypted_token):
    return _get_fernet().decrypt(encrypted_token.encode()).decode()