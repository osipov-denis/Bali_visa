"""
Encryption utilities for sensitive data.

Uses Fernet symmetric encryption (AES-128-CBC) for password storage.
Key must be stored in ENCRYPTION_KEY environment variable.

Example:
    >>> from utils.crypto import encrypt_password, decrypt_password
    >>> encrypted = encrypt_password("my_password123")
    >>> decrypted = decrypt_password(encrypted)
    >>> assert decrypted == "my_password123"
"""

import os
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken


def generate_encryption_key() -> str:
    """
    Generate a new Fernet encryption key.

    Returns:
        Base64-encoded encryption key as string.

    Example:
        >>> key = generate_encryption_key()
        >>> print(f"Add to .env: ENCRYPTION_KEY={key}")
    """
    return Fernet.generate_key().decode()


def _get_cipher() -> Fernet:
    """
    Get Fernet cipher instance from environment variable.

    Returns:
        Fernet cipher instance.

    Raises:
        ValueError: If ENCRYPTION_KEY is not set in environment.
    """
    encryption_key = os.getenv("ENCRYPTION_KEY")
    if not encryption_key:
        raise ValueError(
            "ENCRYPTION_KEY not found in environment variables. "
            "Generate one with: python -c 'from utils.crypto import generate_encryption_key; print(generate_encryption_key())'"
        )

    try:
        return Fernet(encryption_key.encode())
    except Exception as e:
        raise ValueError(f"Invalid ENCRYPTION_KEY format: {e}")


def encrypt_password(password: str) -> str:
    """
    Encrypt a password using Fernet symmetric encryption.

    Args:
        password: Plain text password to encrypt.

    Returns:
        Base64-encoded encrypted password as string.

    Raises:
        ValueError: If ENCRYPTION_KEY is not set or invalid.

    Example:
        >>> encrypted = encrypt_password("secretpass123")
        >>> print(encrypted)  # gAAAAABf...
    """
    if not password:
        raise ValueError("Password cannot be empty")

    cipher = _get_cipher()
    encrypted_bytes = cipher.encrypt(password.encode())
    return encrypted_bytes.decode()


def decrypt_password(encrypted_password: str) -> str:
    """
    Decrypt a password encrypted with encrypt_password().

    Args:
        encrypted_password: Base64-encoded encrypted password.

    Returns:
        Decrypted plain text password.

    Raises:
        ValueError: If ENCRYPTION_KEY is not set, invalid, or decryption fails.
        InvalidToken: If encrypted_password is corrupted or uses wrong key.

    Example:
        >>> encrypted = encrypt_password("secretpass123")
        >>> decrypted = decrypt_password(encrypted)
        >>> assert decrypted == "secretpass123"
    """
    if not encrypted_password:
        raise ValueError("Encrypted password cannot be empty")

    cipher = _get_cipher()
    try:
        decrypted_bytes = cipher.decrypt(encrypted_password.encode())
        return decrypted_bytes.decode()
    except InvalidToken:
        raise ValueError("Failed to decrypt password: invalid token or wrong encryption key")


def is_encrypted(text: str) -> bool:
    """
    Check if a string appears to be Fernet-encrypted.

    This is a simple heuristic check, not cryptographically verified.

    Args:
        text: String to check.

    Returns:
        True if text looks like Fernet-encrypted data, False otherwise.

    Example:
        >>> encrypted = encrypt_password("test")
        >>> is_encrypted(encrypted)  # True
        >>> is_encrypted("plaintext")  # False
    """
    if not text:
        return False

    # Fernet tokens start with "gAAAAA" (base64 of version + timestamp)
    # and are typically 100+ characters
    return text.startswith("gAAAAA") and len(text) > 80


# CLI utility for key generation
if __name__ == "__main__":
    print("=== Fernet Encryption Key Generator ===")
    print("\nGenerated encryption key:")
    key = generate_encryption_key()
    print(f"\n{key}\n")
    print("Add this to your .env file:")
    print(f"ENCRYPTION_KEY={key}")
    print("\n⚠️  Keep this key secret! Never commit it to git.")
