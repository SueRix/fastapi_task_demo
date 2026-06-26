import os
from fastapi import FastAPI, UploadFile, File, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordRequestForm

from services import ImageService
from storage import FileStorage
from auth import create_access_token, get_current_user, get_current_superuser

app = FastAPI(title="Advanced Layered Watermark API with JWT")


@app.post("/token", summary="Login to get JWT token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    role = "superuser" if form_data.username == "admin" else "user"
    token = create_access_token(data={"sub": form_data.username, "role": role})

    return {"access_token": token, "token_type": "bearer"}


#PROTECTED ENDPOINTS

@app.post("/upload", summary="Upload image (Unmarked)")
async def upload_image(
        file: UploadFile = File(...),
        current_user: dict = Depends(get_current_user)
):
    filename = ImageService.process_user_upload(file)
    return {"status": "success", "folder": "unmarked", "filename": filename, "uploaded_by": current_user.get("sub")}


@app.post("/watermark/{filename}", summary="Watermark a single specific image")
async def watermark_single(
        filename: str,
        watermark_text: str = Query("SUPERUSER", description="Custom watermark text"),
        _superuser: dict = Depends(get_current_superuser),
):
    processed_filename = ImageService.process_single_watermark(filename, watermark_text)
    return {"status": "success", "folder": "marked", "filename": processed_filename, "watermark": watermark_text}


@app.post("/batch-watermark", summary="Batch process unmarked images")
async def batch_watermark(
        watermark_text: str = Query("BATCH_WM", description="Custom watermark text for the batch"),
        _superuser: dict = Depends(get_current_superuser)  # Superuser auth
):
    """Applies a watermark to all unmarked images. Requires superuser token."""
    log = ImageService.run_batch_watermarking(watermark_text)
    return {
        "message": "Batch processing completed.",
        "processed_count": len(log),
        "details": log
    }


@app.get("/photos", summary="List all media files")
async def list_photos(_current_user: dict = Depends(get_current_user)):
    unmarked = FileStorage.list_unmarked_files()
    marked = FileStorage.list_marked_files()
    return {
        "unmarked_folder_count": len(unmarked),
        "marked_folder_count": len(marked),
        "unmarked_folder_files": unmarked,
        "marked_folder_files": marked
    }


@app.get("/photos/{filename}", summary="Get a specific photo")
async def get_photo(filename, _current_user: dict = Depends(get_current_user)):
    try:
        marked_path = FileStorage.get_marked_path(filename)
        unmarked_path = FileStorage.get_unmarked_path(filename)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    if os.path.exists(marked_path):
        return FileResponse(marked_path)

    if os.path.exists(unmarked_path):
        return FileResponse(unmarked_path)

    raise HTTPException(status_code=404, detail="File not found in any folder.")


@app.delete("/photos/{filename}", summary="Delete a specific photo")
async def delete_photo(
        filename: str,
        _current_user: dict = Depends(get_current_user)
):
    ImageService.delete_single_photo(filename)
    return {"status": "success", "message": f"File '{filename}' has been successfully deleted."}


@app.delete("/photos", summary="Delete all photos (Clear storage)")
async def delete_all_photos(
        _superuser: dict = Depends(get_current_superuser)
):
    stats = ImageService.delete_all_photos()
    return {
        "status": "success",
        "message": "All photos have been deleted from the server.",
        "details": stats
    }