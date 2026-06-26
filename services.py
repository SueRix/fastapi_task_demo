import os

from fastapi import UploadFile, HTTPException

from storage import FileStorage
from utils import apply_watermark


class ImageService:
    @staticmethod
    def _safe_filename(file):
        try:
            return FileStorage.sanitize_filename(file.filename)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid filename.")

    @staticmethod
    def process_user_upload(file):
        """Processes a standard upload by saving the image without a watermark."""
        safe_name = ImageService._safe_filename(file)
        if not FileStorage.is_valid_extension(safe_name):
            raise HTTPException(status_code=400, detail="Unsupported file format.")

        FileStorage.save_to_unmarked(file)
        return safe_name

    @staticmethod
    def process_superuser_upload(file: UploadFile, text: str) -> str:
        """Processes a superuser upload by immediately applying a custom watermark."""
        safe_name = ImageService._safe_filename(file)
        if not FileStorage.is_valid_extension(safe_name):
            raise HTTPException(status_code=400, detail="Unsupported file format.")

        temp_path = FileStorage.save_temp_file(file)
        final_path = FileStorage.get_marked_path(safe_name)

        try:
            apply_watermark(temp_path, final_path, text)
        finally:
            FileStorage.delete_unmarked_file(f"temp_{safe_name}")

        return safe_name

    @staticmethod
    def run_batch_watermarking(text: str) -> list:
        """Applies a watermark to all unmarked images and moves them to the marked folder."""
        unmarked_files = FileStorage.list_unmarked_files()
        processed_log = []

        for filename in unmarked_files:
            if not FileStorage.is_valid_extension(filename):
                continue

            input_path = FileStorage.get_unmarked_path(filename)
            output_path = FileStorage.get_marked_path(filename)

            apply_watermark(input_path, output_path, text)
            FileStorage.delete_unmarked_file(filename)

            processed_log.append({"filename": filename, "moved_to": "marked"})

        return processed_log

    @staticmethod
    def process_single_watermark(filename: str, text: str) -> str:
        """Applies a watermark to a specific unmarked image and moves it."""
        try:
            safe_name = FileStorage.sanitize_filename(filename)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid filename.")

        unmarked_files = FileStorage.list_unmarked_files()
        if safe_name not in unmarked_files:
            raise HTTPException(status_code=404, detail="File not found in unmarked folder.")

        input_path = FileStorage.get_unmarked_path(safe_name)
        output_path = FileStorage.get_marked_path(safe_name)

        apply_watermark(input_path, output_path, text)
        FileStorage.delete_unmarked_file(safe_name)

        return safe_name

    @staticmethod
    def delete_single_photo(filename: str):
        try:
            safe_name = FileStorage.sanitize_filename(filename)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid filename.")

        unmarked_path = FileStorage.get_unmarked_path(safe_name)
        marked_path = FileStorage.get_marked_path(safe_name)

        deleted = False

        if os.path.exists(unmarked_path):
            FileStorage.delete_unmarked_file(safe_name)
            deleted = True

        if os.path.exists(marked_path):
            FileStorage.delete_marked_file(safe_name)
            deleted = True

        if not deleted:
            raise HTTPException(status_code=404, detail="File not found in any folder.")

    @staticmethod
    def delete_all_photos() -> dict:
        unmarked_files = FileStorage.list_unmarked_files()
        marked_files = FileStorage.list_marked_files()

        for filename in unmarked_files:
            FileStorage.delete_unmarked_file(filename)

        for filename in marked_files:
            FileStorage.delete_marked_file(filename)

        return {
            "deleted_from_unmarked": len(unmarked_files),
            "deleted_from_marked": len(marked_files)
        }