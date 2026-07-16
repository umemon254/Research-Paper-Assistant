import os
import shutil
from app.config import UPLOAD_DIR

os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_uploaded_file(upload_file) -> str:
    """Saves a FastAPI UploadFile to disk and returns the saved path."""
    dest_path = os.path.join(UPLOAD_DIR, upload_file.filename)
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return dest_path
