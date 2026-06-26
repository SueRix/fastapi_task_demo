import os
from typing import List

from fastapi import UploadFile

from config import UNMARKED_DIR, MARKED_DIR, ALLOWED_EXTENSIONS


class FileStorage:
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Returns a safe basename without path traversal components."""
        safe = os.path.basename(filename.replace("\\", "/"))
        if not safe or safe in (".", ".."):
            raise ValueError("Invalid filename.")
        return safe

    @staticmethod
    def _resolve_path(base_dir, filename) -> str:
        safe_name = FileStorage.sanitize_filename(filename)
        base = os.path.abspath(base_dir)
        path = os.path.abspath(os.path.join(base, safe_name))
        if os.path.commonpath([base, path]) != base:
            raise ValueError("Invalid filename.")
        return path

    @staticmethod
    def is_valid_extension(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in ALLOWED_EXTENSIONS

    @staticmethod
    def save_to_unmarked(file):
        safe_name = FileStorage.sanitize_filename(file.filename)
        path = FileStorage._resolve_path(UNMARKED_DIR, safe_name)

        content = file.file.read()
        with open(path, "wb") as buffer:
            buffer.write(content)

        return path

    @staticmethod
    def save_temp_file(file):
        safe_name = FileStorage.sanitize_filename(file.filename)
        path = FileStorage._resolve_path(UNMARKED_DIR, f"temp_{safe_name}")

        content = file.file.read()
        with open(path, "wb") as buffer:
            buffer.write(content)

        return path

    @staticmethod
    def get_marked_path(filename):
        return FileStorage._resolve_path(MARKED_DIR, filename)

    @staticmethod
    def get_unmarked_path(filename):
        return FileStorage._resolve_path(UNMARKED_DIR, filename)

    @staticmethod
    def delete_unmarked_file(filename):
        path = FileStorage._resolve_path(UNMARKED_DIR, filename)
        if os.path.exists(path):
            os.remove(path)

    @staticmethod
    def list_unmarked_files():
        return [f for f in os.listdir(UNMARKED_DIR) if not f.startswith("temp_")]

    @staticmethod
    def list_marked_files():
        return os.listdir(MARKED_DIR)

    @staticmethod
    def delete_marked_file(filename: str):
        path = FileStorage._resolve_path(MARKED_DIR, filename)
        if os.path.exists(path):
            os.remove(path)