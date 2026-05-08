"""
Password Hashing — SHA-256 with salt.
Mirrors the pattern from CSE447_Lab_6_Hashing.ipynb:
    stored_hash = sha256(salt + password)
No PBKDF2, no HMAC. Pure SHA-256 as shown in the lab.
"""

import os
from .sha256 import sha256

SALT_SIZE = 32   # 256-bit random salt


def generate_salt() -> bytes:
    """Generate a cryptographically random 32-byte salt."""
    return os.urandom(SALT_SIZE)


def hash_password(password: str, salt: bytes = None):
    """
    Hash a password using SHA-256 with a salt.
    Formula: hash = SHA-256(salt || password || salt)
    Returns (hash_hex, salt_hex)
    """
    if salt is None:
        salt = generate_salt()
    if isinstance(password, str):
        password = password.encode('utf-8')
    digest = sha256(salt + password + salt)
    return digest.hex(), salt.hex()


def verify_password(password: str, stored_hash_hex: str, salt_hex: str) -> bool:
    """Verify a password against its stored SHA-256 hash and salt."""
    salt = bytes.fromhex(salt_hex)
    new_hash, _ = hash_password(password, salt)
    # Constant-time comparison
    if len(new_hash) != len(stored_hash_hex):
        return False
    result = 0
    for a, b in zip(new_hash, stored_hash_hex):
        result |= ord(a) ^ ord(b)
    return result == 0
