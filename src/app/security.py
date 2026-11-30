import base64
import hashlib
import hmac
import json
import os
import time


PBKDF2_ITERATIONS = 120_000
PASSWORD_HASH_PREFIX = "pbkdf2_sha256"


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return "$".join([
        PASSWORD_HASH_PREFIX,
        str(PBKDF2_ITERATIONS),
        _base64url(salt),
        _base64url(digest),
    ])


def verify_password(password, stored_hash):
    try:
        prefix, raw_iterations, raw_salt, raw_digest = stored_hash.split("$", 3)
        if prefix != PASSWORD_HASH_PREFIX:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            _unbase64url(raw_salt),
            int(raw_iterations),
        )
        return hmac.compare_digest(_base64url(digest), raw_digest)
    except (AttributeError, TypeError, ValueError):
        return False


def create_token(user_id, secret, ttl_seconds, now=None):
    issued_at = int(now if now is not None else time.time())
    payload = {
        "sub": user_id,
        "iat": issued_at,
        "exp": issued_at + ttl_seconds,
    }
    encoded_payload = _base64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = _token_signature(encoded_payload, secret)
    return f"{encoded_payload}.{signature}"


def verify_token(token, secret, now=None):
    try:
        encoded_payload, signature = token.split(".", 1)
        if not hmac.compare_digest(_token_signature(encoded_payload, secret), signature):
            return None
        payload = json.loads(_unbase64url(encoded_payload).decode("utf-8"))
    except (AttributeError, TypeError, ValueError, json.JSONDecodeError):
        return None

    expires_at = payload.get("exp")
    if not isinstance(expires_at, int) or expires_at < int(now if now is not None else time.time()):
        return None
    return payload.get("sub")


def _token_signature(encoded_payload, secret):
    digest = hmac.new(secret.encode("utf-8"), encoded_payload.encode("ascii"), hashlib.sha256).digest()
    return _base64url(digest)


def _base64url(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _unbase64url(value):
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("ascii"))
