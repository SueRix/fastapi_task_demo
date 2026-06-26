import os

from dotenv import load_dotenv

load_dotenv()

BASE_UPLOAD_DIR = "uploads"
UNMARKED_DIR = os.path.join(BASE_UPLOAD_DIR, "unmarked")
MARKED_DIR = os.path.join(BASE_UPLOAD_DIR, "marked")
STATIC_DIR = "static"

DEFAULT_WATERMARK_PATH = os.path.join(STATIC_DIR, "default_watermark.png")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

SECRET_KEY="7b9e3f4a1c8d2e6b5f0a9b8c7d6e5f4a3b2c1d0e9f8a7b6c5d4e3f2a1b0c9d8e"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

os.makedirs(UNMARKED_DIR, exist_ok=True)
os.makedirs(MARKED_DIR, exist_ok=True)
