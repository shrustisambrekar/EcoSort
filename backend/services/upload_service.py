import os
import uuid
import time
from werkzeug.utils import secure_filename
from config import Config

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def ensure_upload_dirs():
    base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), Config.UPLOAD_FOLDER)
    avatars_dir = os.path.join(base_dir, "avatars")
    banners_dir = os.path.join(base_dir, "banners")
    os.makedirs(avatars_dir, exist_ok=True)
    os.makedirs(banners_dir, exist_ok=True)
    return avatars_dir, banners_dir


def save_profile_image(file_obj, subfolder="avatars"):
    if not file_obj or file_obj.filename == "":
        raise ValueError("No file provided")

    if not allowed_file(file_obj.filename):
        raise ValueError("Invalid file type. Allowed formats: PNG, JPG, JPEG, WEBP, GIF")

    # Read content to check size
    file_obj.seek(0, os.SEEK_END)
    size = file_obj.tell()
    file_obj.seek(0)

    if size > MAX_FILE_SIZE:
        raise ValueError("File size exceeds 5MB limit")

    avatars_dir, banners_dir = ensure_upload_dirs()
    target_dir = avatars_dir if subfolder == "avatars" else banners_dir

    ext = file_obj.filename.rsplit(".", 1)[1].lower()
    filename = f"{subfolder}_{int(time.time())}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(target_dir, filename)

    file_obj.save(filepath)
    return f"/uploads/{subfolder}/{filename}"
