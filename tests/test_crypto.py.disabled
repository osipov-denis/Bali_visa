"""
Unit tests for cryptography utilities.

Tests password encryption/decryption using Fernet.
"""
import pytest
from cryptography.fernet import InvalidToken

from utils.crypto import encrypt_password, decrypt_password, generate_encryption_key


@pytest.mark.unit
class TestCryptoUtils:
    """Test suite for crypto utilities."""

    def test_encrypt_password_returns_different_value(self):
        """Test that encryption produces different value than plaintext."""
        password = "my_secret_password_123"
        encrypted = encrypt_password(password)

        assert encrypted != password
        assert isinstance(encrypted, str)
        assert len(encrypted) > len(password)  # Encrypted is longer

    def test_decrypt_password_returns_original(self):
        """Test that decryption returns original password."""
        password = "my_secret_password_123"
        encrypted = encrypt_password(password)
        decrypted = decrypt_password(encrypted)

        assert decrypted == password

    def test_encrypt_decrypt_roundtrip(self):
        """Test full encryption/decryption roundtrip."""
        passwords = [
            "simple",
            "with spaces",
            "with-special!@#$%^&*()",
            "unicode_тест_密码",
            "very_long_password_" * 10,
        ]

        for password in passwords:
            encrypted = encrypt_password(password)
            decrypted = decrypt_password(encrypted)
            assert decrypted == password, f"Failed for password: {password}"

    def test_encrypt_empty_string(self):
        """Test encrypting empty string."""
        encrypted = encrypt_password("")
        decrypted = decrypt_password(encrypted)
        assert decrypted == ""

    def test_encrypt_same_password_produces_different_ciphertext(self):
        """Test that encrypting same password twice produces different ciphertext.

        Note: Fernet includes timestamp in ciphertext, so same plaintext
        encrypted at different times will produce different ciphertext.
        """
        password = "test_password"
        encrypted1 = encrypt_password(password)
        encrypted2 = encrypt_password(password)

        # Ciphertext should be different
        assert encrypted1 != encrypted2

        # But both should decrypt to same plaintext
        assert decrypt_password(encrypted1) == password
        assert decrypt_password(encrypted2) == password

    def test_decrypt_invalid_token_raises_error(self):
        """Test that decrypting invalid token raises error."""
        with pytest.raises(InvalidToken):
            decrypt_password("invalid_encrypted_data")

    def test_decrypt_corrupted_token_raises_error(self):
        """Test that decrypting corrupted token raises error."""
        password = "test"
        encrypted = encrypt_password(password)

        # Corrupt the encrypted data
        corrupted = encrypted[:-10] + "corrupted!"

        with pytest.raises(InvalidToken):
            decrypt_password(corrupted)

    def test_encrypt_with_custom_key(self, monkeypatch):
        """Test encryption with custom key from environment."""
        custom_key = generate_encryption_key()
        monkeypatch.setenv("ENCRYPTION_KEY", custom_key.decode())

        password = "test_password"
        encrypted = encrypt_password(password)
        decrypted = decrypt_password(encrypted)

        assert decrypted == password

    def test_generate_encryption_key_returns_valid_key(self):
        """Test that key generation produces valid Fernet key."""
        key = generate_encryption_key()

        assert isinstance(key, bytes)
        assert len(key) == 44  # Fernet keys are 44 bytes (base64 encoded)

    def test_generate_encryption_key_produces_different_keys(self):
        """Test that each key generation produces unique key."""
        key1 = generate_encryption_key()
        key2 = generate_encryption_key()

        assert key1 != key2

    def test_encrypt_with_unicode_characters(self):
        """Test encryption of passwords with various unicode characters."""
        passwords = [
            "Привет мир",  # Russian
            "你好世界",  # Chinese
            "مرحبا بالعالم",  # Arabic
            "🔒🔑💻",  # Emojis
            "Tëst Påsswørd",  # Accented characters
        ]

        for password in passwords:
            encrypted = encrypt_password(password)
            decrypted = decrypt_password(password)
            assert decrypted == password, f"Failed for: {password}"

    def test_encrypt_very_long_password(self):
        """Test encryption of very long password."""
        password = "a" * 10000  # 10,000 characters
        encrypted = encrypt_password(password)
        decrypted = decrypt_password(encrypted)

        assert decrypted == password
        assert len(encrypted) > len(password)

    @pytest.mark.parametrize("password", [
        "test123",
        "P@ssw0rd!",
        "my-email@example.com",
        "user:pass",
        "key=value&foo=bar",
    ])
    def test_encrypt_common_password_formats(self, password):
        """Test encryption of common password formats."""
        encrypted = encrypt_password(password)
        decrypted = decrypt_password(encrypted)
        assert decrypted == password
