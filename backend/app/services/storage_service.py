"""Encrypted file storage & strict upload validation (magic bytes, size, page count, metadata stripping)."""
import hashlib
import io
import os
import re
import uuid
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import HTTPException, status
import pdfplumber
from PIL import Image
from app.core.config import get_settings
from app.core.crypto import LocalEnvKeyProvider

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_PDF_PAGES = 20
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
RISKY_PDF_TOKENS = (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile", b"/RichMedia")


def sanitize_filename(name: str) -> str:
    base = Path(name or "report").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned[:120] or "report"


def detect_magic_mime(data: bytes) -> str | None:
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith(b"\xFF\xD8\xFF"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    return None


def validate_and_sanitize_upload(filename: str, raw_bytes: bytes) -> dict:
    if not raw_bytes or len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be non-empty and at most 10 MB.",
        )

    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file extension. Only PDF, JPG, and PNG are allowed.",
        )

    mime = detect_magic_mime(raw_bytes)
    if not mime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file signature (magic bytes do not match PDF, JPG, or PNG).",
        )

    if (ext == ".pdf" and mime != "application/pdf") or (
        ext in (".jpg", ".jpeg") and mime != "image/jpeg"
    ) or (ext == ".png" and mime != "image/png"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File extension does not match actual file content.",
        )

    page_count = 1
    sanitized_bytes = raw_bytes

    if mime == "application/pdf":
        for tok in RISKY_PDF_TOKENS:
            if tok in raw_bytes:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="PDF contains disallowed active/embedded content.",
                )
        try:
            with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
                page_count = len(pdf.pages)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Corrupt or encrypted PDF cannot be processed.",
            ) from exc
        if page_count < 1 or page_count > MAX_PDF_PAGES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"PDF page count must be between 1 and {MAX_PDF_PAGES} (found {page_count}).",
            )
    else:
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                img.verify()
            with Image.open(io.BytesIO(raw_bytes)) as img:
                clean = Image.new(img.mode if img.mode in ("RGB", "L") else "RGB", img.size)
                clean.putdata(list(img.convert(clean.mode).getdata()))
                out_buf = io.BytesIO()
                fmt = "JPEG" if mime == "image/jpeg" else "PNG"
                clean.save(out_buf, format=fmt)
                sanitized_bytes = out_buf.getvalue()
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or corrupted image file.",
            ) from exc

    return {
        "sanitized_filename": safe_name,
        "mime_type": mime,
        "page_count": page_count,
        "sanitized_bytes": sanitized_bytes,
        "file_size_bytes": len(sanitized_bytes),
        "sha256": hashlib.sha256(sanitized_bytes).hexdigest(),
    }


class EncryptedBlobStore:
    def __init__(self, base_dir: str | None = None) -> None:
        self._base_dir = Path(base_dir or get_settings().STORAGE_DIR)
        self._key_provider = LocalEnvKeyProvider()

    def save_encrypted(self, data: bytes) -> str:
        self._base_dir.mkdir(parents=True, exist_ok=True)
        storage_key = f"{uuid.uuid4()}.enc"
        _, key = self._key_provider.get_key_version_and_bytes()
        nonce = os.urandom(12)
        ct = AESGCM(key).encrypt(nonce, data, None)
        (self._base_dir / storage_key).write_bytes(nonce + ct)
        return storage_key

    def read_decrypted(self, storage_key: str) -> bytes:
        path = self._base_dir / Path(storage_key).name
        raw = path.read_bytes()
        nonce, ct = raw[:12], raw[12:]
        _, key = self._key_provider.get_key_version_and_bytes()
        return AESGCM(key).decrypt(nonce, ct, None)

    def delete(self, storage_key: str) -> None:
        path = self._base_dir / Path(storage_key).name
        if path.exists():
            path.unlink()


blob_store = EncryptedBlobStore()
