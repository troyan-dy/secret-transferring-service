import hashlib

KEY_SALT = 123


def create_key(password: str, token: str) -> str:
    raw_key = f"{KEY_SALT}_{password}_{token}".encode("utf-8")
    return hashlib.sha256(raw_key).hexdigest()
