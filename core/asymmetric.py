import base64
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization


class RSACipher:
    """RSA-2048 asymmetric encryption/decryption using OAEP padding."""

    def __init__(self):
        self._private_key = None
        self._public_key = None

    def generate_keys(self) -> None:
        self._private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        self._public_key = self._private_key.public_key()

    @property
    def has_keys(self) -> bool:
        return self._private_key is not None

    def encrypt(self, plaintext: str) -> str:
        if self._public_key is None:
            raise ValueError("No keys available. Call generate_keys() first.")
        ciphertext = self._public_key.encrypt(
            plaintext.encode("utf-8"),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        return base64.b64encode(ciphertext).decode()

    def decrypt(self, ciphertext_b64: str) -> str:
        if self._private_key is None:
            raise ValueError("No keys available. Call generate_keys() first.")
        plaintext = self._private_key.decrypt(
            base64.b64decode(ciphertext_b64),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        return plaintext.decode("utf-8")

    def get_public_key_pem(self) -> str:
        if self._public_key is None:
            return ""
        return self._public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode()

    def get_private_key_pem(self) -> str:
        if self._private_key is None:
            return ""
        return self._private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode()
