"""
Two-Factor Authentication using SHA-256 static PIN.
The user sets a 6-digit PIN during registration.
The PIN is stored as SHA-256(salt || pin || salt).
During login, the user re-enters this PIN as the second factor.

This satisfies the lab's two-step authentication requirement
using only our SHA-256 algorithm — no TOTP, no SHA-1.
"""

import os
from .sha256 import sha256

SALT_SIZE = 16


def generate_pin_salt() -> bytes:
    """Generate a random 16-byte salt for the PIN."""
    return os.urandom(SALT_SIZE)


def hash_pin(pin: str, salt: bytes = None):
    """
    Hash a 6-digit PIN with a salt using SHA-256.
    Returns (hash_hex, salt_hex)
    """
    if salt is None:
        salt = generate_pin_salt()
    if isinstance(pin, str):
        pin = pin.encode('utf-8')
    digest = sha256(salt + pin + salt)
    return digest.hex(), salt.hex()


def verify_pin(pin: str, stored_hash_hex: str, salt_hex: str) -> bool:
    """Verify a PIN against its stored SHA-256 hash and salt."""
    salt = bytes.fromhex(salt_hex)
    new_hash, _ = hash_pin(pin, salt)
    if len(new_hash) != len(stored_hash_hex):
        return False
    result = 0
    for a, b in zip(new_hash, stored_hash_hex):
        result |= ord(a) ^ ord(b)
    return result == 0
