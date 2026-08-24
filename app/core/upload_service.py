import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional
import aiofiles
from fastapi import UploadFile, HTTPException, status

# Upload directories
UPLOAD_DIR = Path("app/static/images/uploads")
TEACHER_UPLOAD_DIR = UPLOAD_DIR / "teachers"
TEMP_DIR = UPLOAD_DIR / "temp"

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TEACHER_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Allowed file types
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".pdf", ".doc", ".docx"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return Path(filename).suffix.lower()


def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return get_file_extension(filename) in ALLOWED_EXTENSIONS


def get_unique_filename(original_filename: str, prefix: str = "") -> str:
    """Generate a unique filename"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extension = get_file_extension(original_filename)
    
    if prefix:
        return f"{prefix}_{timestamp}{extension}"
    return f"{timestamp}{extension}"


async def save_uploaded_file(
    file: UploadFile,
    category: str = "teachers",
    prefix: str = "",
    max_size: int = MAX_FILE_SIZE
) -> dict:
    """
    Save an uploaded file and return file info
    
    Args:
        file: UploadFile object
        category: 'teachers', 'lessons', 'temp'
        prefix: Optional prefix for filename
        max_size: Maximum file size in bytes
    
    Returns:
        dict with filename, filepath, url, size
    """
    
    # Check file size
    file_size = 0
    content = await file.read()
    file_size = len(content)
    
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {max_size // (1024*1024)}MB"
        )
    
    # Check file type
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Determine save directory
    if category == "teachers":
        save_dir = TEACHER_UPLOAD_DIR
    elif category == "temp":
        save_dir = TEMP_DIR
    else:
        save_dir = UPLOAD_DIR / category
        save_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    unique_filename = get_unique_filename(file.filename, prefix)
    file_path = save_dir / unique_filename
    
    # Save file
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    
    # Return file info
    return {
        "filename": unique_filename,
        "original_filename": file.filename,
        "filepath": str(file_path),
        "url": f"/static/images/uploads/{category}/{unique_filename}",
        "size": file_size,
        "extension": get_file_extension(file.filename)
    }


async def delete_file(filepath: str) -> bool:
    """Delete a file from the filesystem"""
    try:
        path = Path(filepath)
        if path.exists():
            path.unlink()
            return True
        return False
    except Exception as e:
        print(f"Error deleting file: {e}")
        return False


def get_file_url(filename: str, category: str = "teachers") -> str:
    """Get the URL for a file"""
    return f"/static/images/uploads/{category}/{filename}"


async def move_temp_file(temp_filename: str, target_category: str) -> dict:
    """Move a file from temp to permanent location"""
    temp_path = TEMP_DIR / temp_filename
    
    if not temp_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Temporary file not found"
        )
    
    # Determine target directory
    if target_category == "teachers":
        target_dir = TEACHER_UPLOAD_DIR
    else:
        target_dir = UPLOAD_DIR / target_category
        target_dir.mkdir(parents=True, exist_ok=True)
    
    target_path = target_dir / temp_filename
    
    # Move file
    shutil.move(str(temp_path), str(target_path))
    
    return {
        "filename": temp_filename,
        "url": f"/static/images/uploads/{target_category}/{temp_filename}",
        "filepath": str(target_path)
    }


async def cleanup_temp_files(older_than_hours: int = 24):
    """Delete temporary files older than specified hours"""
    import time
    current_time = time.time()
    
    for file_path in TEMP_DIR.iterdir():
        if file_path.is_file():
            file_age_hours = (current_time - file_path.stat().st_mtime) / 3600
            if file_age_hours > older_than_hours:
                file_path.unlink()
                print(f"Deleted old temp file: {file_path.name}")