import os
import shutil
from app.config import UPLOAD_DIR

os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_uploaded_file(upload_file) -> str:
    """Saves a Flask FileStorage object to disk and returns the saved path."""
    dest_path = os.path.join(UPLOAD_DIR, upload_file.filename)
    upload_file.save(dest_path)
    return dest_path
