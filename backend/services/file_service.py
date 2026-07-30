"""
Validates and saves an uploaded waste-item photo to local disk. Swap this
out for a cloud bucket (e.g. Supabase Storage) later without touching any
caller — they only ever see save_upload()'s return value.
"""

import os
import uuid
from PIL import Image
from config import Config

# Phase 4 (AI classifier) uses its own, narrower validation rules than the
# general upload endpoint from Phase 3 — kept separate so save_upload()'s
# existing behavior/contract for /api/upload-image doesn't change.
AI_ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
AI_MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def save_upload(file_storage):
    """
    Validates and saves an uploaded image.
    Returns (filename, error_message) — exactly one will be None.
    """
    return _validate_and_save(file_storage, Config.ALLOWED_EXTENSIONS, Config.MAX_CONTENT_LENGTH)


def save_upload_ai(file_storage):
    """
    Same as save_upload(), but enforces the AI classifier endpoint's own
    rules (jpg/jpeg/png only, 5MB max) per the Phase 4 spec.
    Returns (filename, error_message) — exactly one will be None.
    """
    return _validate_and_save(file_storage, AI_ALLOWED_EXTENSIONS, AI_MAX_CONTENT_LENGTH)


def _validate_and_save(file_storage, allowed_extensions, max_bytes):
    if file_storage is None or file_storage.filename == "":
        return None, "No file selected"

    if "." not in file_storage.filename or file_storage.filename.rsplit(".", 1)[1].lower() not in allowed_extensions:
        allowed = ", ".join(sorted(allowed_extensions))
        return None, f"Unsupported file type. Allowed: {allowed}"

    # Check size without loading the whole file into memory
    file_storage.stream.seek(0, os.SEEK_END)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    if size > max_bytes:
        return None, f"File too large. Maximum size is {max_bytes // (1024 * 1024)}MB"

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"

    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
    file_storage.save(filepath)

    # Guard against spoofed extensions (e.g. a .exe renamed to .png) by
    # actually trying to decode it as an image.
    try:
        with Image.open(filepath) as img:
            img.verify()
    except Exception:
        os.remove(filepath)
        return None, "The uploaded file is not a valid image"

    return filename, None
