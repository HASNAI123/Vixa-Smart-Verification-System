from django.conf import settings
import os


def validate_file_type(filename):
    """
    Validate if file type is allowed.
    
    Args:
        filename: Name of the file
    
    Returns:
        tuple: (is_valid, error_message)
    """
    file_extension = filename.split('.')[-1].lower()
    
    if file_extension not in settings.ALLOWED_FILE_TYPES:
        return False, f"File type '.{file_extension}' is not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}"
    
    return True, None


def validate_file_size(file_size):
    """
    Validate if file size is within limits.
    
    Args:
        file_size: Size of the file in bytes
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if file_size > settings.MAX_UPLOAD_SIZE:
        max_size_mb = settings.MAX_UPLOAD_SIZE / (1024 * 1024)
        return False, f"File size exceeds maximum allowed size of {max_size_mb}MB"
    
    return True, None


def get_file_extension(filename):
    """
    Get file extension from filename.
    
    Args:
        filename: Name of the file
    
    Returns:
        str: File extension in lowercase
    """
    return filename.split('.')[-1].lower()


def format_file_size(size_in_bytes):
    """
    Format file size in human-readable format.
    
    Args:
        size_in_bytes: File size in bytes
    
    Returns:
        str: Formatted file size
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} TB"
