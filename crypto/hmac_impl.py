"""
Message Authentication Code (MAC) using SHA-256.
Fulfills the lab requirement for MAC / data integrity.

Formula: MAC = SHA-256(secret_key || message || secret_key)
This is a Sandwich-MAC / Secret-Prefix-Suffix construction — no HMAC needed.
All integrity checks use only SHA-256.
"""

from .sha256 import sha256


def compute_mac(key: bytes, message: bytes) -> bytes:
    """
    Compute a SHA-256-based MAC.
    MAC = SHA-256(key || message || key)
    """
    if isinstance(key, str):
        key = key.encode('utf-8')
    if isinstance(message, str):
        message = message.encode('utf-8')
    return sha256(key + message + key)


def verify_mac(key: bytes, message: bytes, tag: bytes) -> bool:
    """Verify a MAC tag. Returns True if valid."""
    expected = compute_mac(key, message)
    if len(expected) != len(tag):
        return False
    result = 0
    for a, b in zip(expected, tag):
        result |= a ^ b
    return result == 0
