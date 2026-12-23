
import os
import uuid

from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {
    "pdf",
    "jpg",
    "jpeg",
    "png"
}

MAX_UPLOAD_SIZE = 16 * 1024 * 1024
ALLOWED_DOCUMENT_TYPES = {
    "PATTA",
    "CHITTA",
    "ENCUMBRANCE_CERTIFICATE",
    "SALE_DEED",
    "SUPPORTING_DOC",
}
FILE_SIGNATURES = {
    "pdf": (b"%PDF-",),
    "png": (b"\x89PNG\r\n\x1a\n",),
    "jpg": (b"\xff\xd8\xff",),
    "jpeg": (b"\xff\xd8\xff",),
}


def allowed_file(filename):
    """
    Check whether the uploaded file has a supported extension.
    """

    if not filename:
        return False

    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS


def validate_uploaded_file(file_obj, max_size=MAX_UPLOAD_SIZE):
    """Validate the filename, size, and file signature before saving."""
    if file_obj is None or not file_obj.filename or not allowed_file(file_obj.filename):
        return False, "Unsupported file type. Allowed types: PDF, JPG, JPEG, PNG."

    original_name = secure_filename(file_obj.filename)
    if not original_name or "." not in original_name:
        return False, "The uploaded filename is invalid."

    extension = original_name.rsplit(".", 1)[1].lower()
    stream = file_obj.stream
    try:
        current_position = stream.tell()
        stream.seek(0, os.SEEK_END)
        file_size = stream.tell()
        stream.seek(0)
        header = stream.read(16)
        stream.seek(current_position)
    except (AttributeError, OSError):
        return False, "The uploaded file could not be inspected safely."

    if file_size <= 0:
        return False, "The uploaded file is empty."
    if file_size > max_size:
        return False, f"The uploaded file exceeds the {max_size // (1024 * 1024)} MB limit."
    if not any(header.startswith(signature) for signature in FILE_SIGNATURES[extension]):
        return False, "The file content does not match its extension."

    return True, None


def save_uploaded_file(
    file_obj,
    upload_folder,
    sub_folder=None,
    max_size=MAX_UPLOAD_SIZE,
):
    """
    Save an uploaded file and return file metadata.
    """

    if file_obj is None:
        raise ValueError("No file provided")

    if not file_obj.filename:
        raise ValueError("Invalid file name")

    valid, error = validate_uploaded_file(file_obj, max_size=max_size or MAX_UPLOAD_SIZE)
    if not valid:
        raise ValueError(error)

    # Create safe original filename
    original_name = secure_filename(file_obj.filename)

    # Extract extension
    file_extension = original_name.rsplit(".", 1)[1].lower()

    # Generate unique filename
    unique_filename = (
        f"{uuid.uuid4().hex}.{file_extension}"
    )

    # Build upload directory
    target_folder = upload_folder

    if sub_folder:
        target_folder = os.path.join(
            upload_folder,
            sub_folder
        )

    # Create directory if it does not exist
    os.makedirs(
        target_folder,
        exist_ok=True
    )

    # Full file path
    full_file_path = os.path.join(
        target_folder,
        unique_filename
    )

    # Save file
    file_obj.save(full_file_path)

    # Get file size
    file_size = os.path.getsize(
        full_file_path
    )

    return {
        "original_name": original_name,
        "file_path": full_file_path,
        "file_type": file_extension,
        "file_size": file_size
    }
