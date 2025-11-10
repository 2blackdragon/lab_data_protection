import os
import pickle
import re

from Crypto.Cipher import ARC4
from Crypto.Hash import SHA
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes

from user import User

SALT_SIZE = 16
KEY_SIZE = 16
SALT_FILE = 'salt.bin'


class PasswordRestrictionError(Exception):
    pass


def check_password(password: str) -> None:
    if not re.search(r'[A-Za-zА-Яа-я]', password):
        raise PasswordRestrictionError('Пароль должен содержать хотя бы одну букву')
    if not re.search(r'[+\-*/]', password):
        raise PasswordRestrictionError('Пароль должен содержать хотя бы одну операцию')


def compute_key(username: str) -> int:
    return sum(ord(char) for char in username) % 256


def hashed_password(password: str, key: int) -> str:
    encrypted = ''
    for char in password:
        new_code = (ord(char) + key) % 256
        encrypted += chr(new_code)
    return encrypted


def get_or_create_salt(salt_file: str = SALT_FILE) -> bytes:
    if os.path.exists(salt_file):
        with open(salt_file, 'rb') as f:
            return f.read()
    salt = get_random_bytes(SALT_SIZE)
    with open(salt_file, 'wb') as f:
        f.write(salt)
    return salt


def derive_key(password: str, salt: bytes) -> bytes:
    return PBKDF2(
        password.encode(), salt, dkLen=KEY_SIZE, count=100000, hmac_hash_module=SHA
    )


def encrypt_data(data: bytes, password: str) -> bytes:
    salt = get_or_create_salt('salt.bin')
    key = derive_key(password, salt)
    cipher = ARC4.new(key)
    ciphertext = cipher.encrypt(data)
    return salt + ciphertext


def decrypt_data(encrypted: bytes, password: str) -> bytes:
    if len(encrypted) < SALT_SIZE:
        raise ValueError('Некорректные данные')
    salt = encrypted[:SALT_SIZE]
    ciphertext = encrypted[SALT_SIZE:]
    key = derive_key(password, salt)
    cipher = ARC4.new(key)
    return cipher.decrypt(ciphertext)


def save_encrypted_db(users_list: list[User], password: str) -> None:
    data = pickle.dumps(users_list)
    encrypted = encrypt_data(data, password)
    with open('users.enc', 'wb') as f:
        f.write(encrypted)


def load_encrypted_db(password: str) -> list[User]:
    if not os.path.exists('users.enc'):
        raise FileNotFoundError('База не найдена')
    with open('users.enc', 'rb') as f:
        encrypted = f.read()
    decrypted = decrypt_data(encrypted, password)
    return pickle.loads(decrypted)
