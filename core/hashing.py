import os
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class AESCipher:
    """AES-256-GCM symmetric encryption/decryption."""

    def __init__(self, key: bytes = None):
        self._key = key if key is not None else AESGCM.generate_key(bit_length=256)
        self._aesgcm = AESGCM(self._key)

    def encrypt(self, plaintext: str) -> tuple[str, str]:
        """Encrypt plaintext. Returns (ciphertext_b64, nonce_b64)."""
        nonce = os.urandom(12)
        ciphertext = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return base64.b64encode(ciphertext).decode(), base64.b64encode(nonce).decode()

    def decrypt(self, ciphertext_b64: str, nonce_b64: str) -> str:
        """Decrypt ciphertext using the stored key and provided nonce."""
        ciphertext = base64.b64decode(ciphertext_b64)
        nonce = base64.b64decode(nonce_b64)
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")

    def get_key_b64(self) -> str:
        return base64.b64encode(self._key).decode()


class SHA256Hasher:
    """SHA-256 message digest."""

    @staticmethod
    def hash(data: str) -> str:
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    @staticmethod
    def hash_b64(data: str) -> str:
        digest = hashlib.sha256(data.encode("utf-8")).digest()
        return base64.b64encode(digest).decode()
