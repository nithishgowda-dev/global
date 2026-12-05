import base64
import hashlib
import hmac
import os
from typing import Protocol
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from app.core.config import get_settings


class KeyProvider(Protocol):
    """KMS-ready key provider interface."""

    def get_key_version_and_bytes(self) -> tuple[str, bytes]: ...


class LocalEnvKeyProvider:
    def get_key_version_and_bytes(self) -> tuple[str, bytes]:
        settings = get_settings()
        raw = base64.b64decode(settings.ENCRYPTION_KEY_B64)
        if len(raw) != 32:
            raw = hashlib.sha256(raw).digest()
        return ("v1", raw)


class CryptoService:
    def __init__(self, key_provider: KeyProvider | None = None) -> None:
        self._provider = key_provider or LocalEnvKeyProvider()

    def encrypt_str(self, plaintext: str | None) -> str | None:
        if plaintext is None:
            return None
        version, key = self._provider.get_key_version_and_bytes()
        nonce = os.urandom(12)
        aes = AESGCM(key)
        ct = aes.encrypt(nonce, plaintext.encode("utf-8"), None)
        encoded = base64.b64encode(nonce + ct).decode("ascii")
        return f"{version}:{encoded}"

    def decrypt_str(self, token: str | None) -> str | None:
        if token is None:
            return None
        version, b64_payload = token.split(":", 1)
        expected_version, key = self._provider.get_key_version_and_bytes()
        if version != expected_version:
            raise ValueError("Unsupported encryption key version")
        raw = base64.b64decode(b64_payload)
        nonce, ct = raw[:12], raw[12:]
        aes = AESGCM(key)
        return aes.decrypt(nonce, ct, None).decode("utf-8")

    @staticmethod
    def hash_identifier(value: str) -> str:
        pepper = get_settings().HASH_PEPPER.encode("utf-8")
        normalized = value.strip().lower().encode("utf-8")
        return hmac.new(pepper, normalized, hashlib.sha256).hexdigest()

    @staticmethod
    def sha256_hex(value: str) -> str:
        return hashlib.sha256(value.encode("utf-8")).hexdigest()


crypto_service = CryptoService()
