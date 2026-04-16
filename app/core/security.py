import secrets
import hashlib
import hashlib
import secrets
import string

def get_password_hash(raw_secret: str) -> str:
    """
    Hashes a raw string using SHA-256
    Used for checking the device_secret against the secret_hash in the DB
    """
    return hashlib.sha256(raw_secret.encode()).hexdigest()

def generate_random_secret(length: int = 32) -> str:
    """
    Generates a secure, random string for the initial device_secret exchange.
    We use 'secrets' instead of 'random' fro cryptographically strong strings.
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def generate_pairing_code() -> str:
    """
    Generates a simple 6-digit numeric code for the PWA pairing handshake
    """
    return ''.join(secrets.choice(string.digits) for _ in range(6))