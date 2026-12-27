import base64
import hashlib
import hmac
import json
import os
from typing import Dict, Optional

from app.core.config import settings


def hash_password(password: str, salt: Optional[str] = None) -> str:
    if salt is None:
        salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return hmac.compare_digest(actual_digest, expected_digest)


def create_session_token(payload: Dict) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(raw).decode("utf-8")
    sig = hmac.new(
        settings.SECRET_KEY.encode("utf-8"), b64_payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return f"{b64_payload}.{sig}"


def parse_session_token(token: Optional[str]) -> Optional[Dict]:
    if not token or "." not in token:
        return None
    b64_payload, sig = token.rsplit(".", 1)
    expected_sig = hmac.new(
        settings.SECRET_KEY.encode("utf-8"), b64_payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return None
    try:
        raw = base64.urlsafe_b64decode(b64_payload.encode("utf-8"))
        data = json.loads(raw.decode("utf-8"))
        if isinstance(data, dict) and "username" in data and "role" in data:
            return data
    except Exception:
        return None
    return None