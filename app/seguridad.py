"""Autenticación mínima: PBKDF2 + cookie firmada con HMAC."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from pathlib import Path

from .db import DATA_DIR

SECRET_PATH = DATA_DIR / ".secret_key"
ITERACIONES = 260_000


def _secret() -> bytes:
    if SECRET_PATH.exists():
        return SECRET_PATH.read_bytes()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    key = secrets.token_bytes(48)
    SECRET_PATH.write_bytes(key)
    try:
        SECRET_PATH.chmod(0o600)
    except OSError:
        pass
    return key


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERACIONES)
    return "pbkdf2_sha256${}${}${}".format(
        ITERACIONES,
        base64.b64encode(salt).decode(),
        base64.b64encode(digest).decode(),
    )


def verificar_password(password: str, almacenado: str) -> bool:
    try:
        _, iters, salt_b64, hash_b64 = almacenado.split("$")
        salt = base64.b64decode(salt_b64)
        esperado = base64.b64decode(hash_b64)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(iters))
        return hmac.compare_digest(digest, esperado)
    except Exception:
        return False


def crear_token(usuario: str, horas: int = 12) -> str:
    payload = {"u": usuario, "exp": int(time.time()) + horas * 3600}
    crudo = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    firma = hmac.new(_secret(), crudo.encode(), hashlib.sha256).hexdigest()
    return f"{crudo}.{firma}"


def leer_token(token: str | None) -> str | None:
    if not token or "." not in token:
        return None
    crudo, firma = token.rsplit(".", 1)
    esperada = hmac.new(_secret(), crudo.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(firma, esperada):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(crudo.encode()))
    except Exception:
        return None
    if payload.get("exp", 0) < time.time():
        return None
    return payload.get("u")
