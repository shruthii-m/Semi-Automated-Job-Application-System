from cryptography.fernet import Fernet
import base64
import hashlib
from app.config import settings


class EncryptionService:
    """Service for encrypting and decrypting sensitive data."""

    def __init__(self):
        # Derive a proper Fernet key from the encryption key
        self.cipher = self._get_cipher()

    def _get_cipher(self):
        """Get Fernet cipher with properly formatted key."""
        # Use the encryption key from settings
        key = settings.ENCRYPTION_KEY.encode()

        # Hash it to get consistent 32 bytes
        hashed = hashlib.sha256(key).digest()

        # Base64 encode for Fernet
        fernet_key = base64.urlsafe_b64encode(hashed)

        return Fernet(fernet_key)

    def encrypt(self, data: str) -> str:
        """Encrypt a string."""
        if not data:
            return ""

        encrypted_bytes = self.cipher.encrypt(data.encode())
        return encrypted_bytes.decode()

    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt a string."""
        if not encrypted_data:
            return ""

        decrypted_bytes = self.cipher.decrypt(encrypted_data.encode())
        return decrypted_bytes.decode()


# Singleton instance
encryption_service = EncryptionService()
