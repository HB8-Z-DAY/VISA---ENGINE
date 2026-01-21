"""
File handling utilities for Visa Engine MVP
Handles file validation, storage, and management
"""

from pathlib import Path
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException
import config

def validate_file_type(file: UploadFile, file_type: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that the uploaded file has an allowed extension

    Args:
        file: FastAPI UploadFile object
        file_type: Type of file (passport, diploma, or contract)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if file_type not in config.ALLOWED_FILE_TYPES:
        return False, f"Unknown file type: {file_type}"

    filename = file.filename
    if not filename:
        return False, "Filename is missing"

    file_extension = Path(filename).suffix.lower()

    allowed_types = config.ALLOWED_FILE_TYPES[file_type]

    if file_extension not in allowed_types:
        allowed_str = ", ".join(allowed_types)
        return False, f"Invalid file type for {file_type}. Allowed: {allowed_str}"

    print(f"[FileHandler] [OK] File type valid for {file_type}: {file_extension}")
    return True, None

async def validate_file_size(file: UploadFile, file_type: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that the uploaded file is within size limits

    Args:
        file: FastAPI UploadFile object
        file_type: Type of file (passport, diploma, or contract)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if file_type not in config.MAX_FILE_SIZES:
        return False, f"Unknown file type: {file_type}"

    # Read file to get size
    contents = await file.read()
    file_size = len(contents)

    # Reset file pointer to beginning
    await file.seek(0)

    max_size = config.MAX_FILE_SIZES[file_type]
    max_size_mb = max_size / (1024 * 1024)

    if file_size > max_size:
        actual_size_mb = file_size / (1024 * 1024)
        return False, f"File too large for {file_type}. Size: {actual_size_mb:.2f}MB, Max: {max_size_mb}MB"

    print(f"[FileHandler] [OK] File size valid for {file_type}: {file_size / (1024 * 1024):.2f}MB")
    return True, None

async def save_file(file: UploadFile, session_id: str, file_type: str) -> str:
    """
    Save uploaded file to session folder

    Args:
        file: FastAPI UploadFile object
        session_id: Unique session identifier
        file_type: Type of file (passport, diploma, or contract)

    Returns:
        str: Path where file was saved

    Raises:
        HTTPException: If validation fails
    """
    # Validate file type
    is_valid_type, type_error = validate_file_type(file, file_type)
    if not is_valid_type:
        print(f"[FileHandler] [ERROR] File type validation failed: {type_error}")
        raise HTTPException(status_code=400, detail=type_error)

    # Validate file size
    is_valid_size, size_error = await validate_file_size(file, file_type)
    if not is_valid_size:
        print(f"[FileHandler] [ERROR] File size validation failed: {size_error}")
        raise HTTPException(status_code=413, detail=size_error)

    # Create session folder
    session_folder = config.UPLOAD_DIR / session_id
    session_folder.mkdir(parents=True, exist_ok=True)

    # Get file extension
    file_extension = Path(file.filename).suffix.lower()

    # Create save path
    save_path = session_folder / f"{file_type}{file_extension}"

    # Save file
    contents = await file.read()
    with open(save_path, "wb") as f:
        f.write(contents)

    print(f"[FileHandler] [OK] Saved {file_type} to: {save_path}")

    return str(save_path)

def get_file_path(session_id: str, file_type: str) -> Optional[Path]:
    """
    Get the path to a saved file

    Args:
        session_id: Unique session identifier
        file_type: Type of file (passport, diploma, or contract)

    Returns:
        Path to file, or None if not found
    """
    session_folder = config.UPLOAD_DIR / session_id

    if not session_folder.exists():
        return None

    # Check for all possible extensions
    allowed_extensions = config.ALLOWED_FILE_TYPES.get(file_type, [])

    for ext in allowed_extensions:
        file_path = session_folder / f"{file_type}{ext}"
        if file_path.exists():
            return file_path

    return None

def delete_session_files(session_id: str) -> bool:
    """
    Delete all files for a session

    Args:
        session_id: Unique session identifier

    Returns:
        bool: True if successful, False otherwise
    """
    import shutil

    session_folder = config.UPLOAD_DIR / session_id

    if session_folder.exists():
        shutil.rmtree(session_folder)
        print(f"[FileHandler] [OK] Deleted session files: {session_id}")
        return True

    print(f"[FileHandler] Session folder not found: {session_id}")
    return False

if __name__ == "__main__":
    print("File handler utilities loaded successfully!")
    print(f"\nAllowed file types:")
    for file_type, extensions in config.ALLOWED_FILE_TYPES.items():
        print(f"  {file_type}: {', '.join(extensions)}")

    print(f"\nMax file sizes:")
    for file_type, size in config.MAX_FILE_SIZES.items():
        size_mb = size / (1024 * 1024)
        print(f"  {file_type}: {size_mb}MB")
