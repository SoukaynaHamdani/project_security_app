import datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa


class CertificateGenerator:
    """Self-signed X.509 certificate generator."""

    def __init__(self):
        self._private_key = None
        self._certificate = None

    def generate(
        self,
        common_name: str = "Crypto App Pro",
        organization: str = "Security Corp",
        country: str = "US",
        validity_days: int = 365,
    ) -> str:
        """Generate a self-signed certificate. Returns PEM-encoded certificate."""
        self._private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )

        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, country),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, organization),
            x509.NameAttribute(NameOID.COMMON_NAME, common_name),
        ])

        now = datetime.datetime.now(datetime.timezone.utc)

        self._certificate = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(self._private_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=validity_days))
            .add_extension(
                x509.BasicConstraints(ca=True, path_length=None),
                critical=True,
            )
            .add_extension(
                x509.SubjectAlternativeName([x509.DNSName("localhost")]),
                critical=False,
            )
            .sign(self._private_key, hashes.SHA256())
        )

        return self._certificate.public_bytes(serialization.Encoding.PEM).decode()

    def get_private_key_pem(self) -> str:
        if self._private_key is None:
            return ""
        return self._private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode()

    def get_certificate_info(self) -> dict:
        if self._certificate is None:
            return {}
        cert = self._certificate
        return {
            "Subject": cert.subject.rfc4514_string(),
            "Issuer": cert.issuer.rfc4514_string(),
            "Serial Number": hex(cert.serial_number),
            "Not Before": cert.not_valid_before_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "Not After": cert.not_valid_after_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "Signature Algorithm": cert.signature_hash_algorithm.name.upper(),
        }
