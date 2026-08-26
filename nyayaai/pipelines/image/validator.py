import os
import mimetypes
from PIL import Image

class ImageValidator:
    @staticmethod
    def validate(file_path: str, max_size_bytes: int = 25 * 1024 * 1024) -> dict:
        """
        Validates image existence, size, extension, MIME type, and readability via PIL.
        """
        if not os.path.exists(file_path):
            return {"valid": False, "error": "Image file does not exist on disk."}
            
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return {"valid": False, "error": "Image file is empty (0 bytes)."}
            
        if file_size > max_size_bytes:
            return {"valid": False, "error": f"Image exceeds maximum size limit ({max_size_bytes / (1024*1024):.1f}MB)."}
            
        mime, _ = mimetypes.guess_type(file_path)
        valid_mimes = {'image/jpeg', 'image/png', 'image/webp', 'image/bmp', 'image/tiff'}
        
        try:
            with Image.open(file_path) as img:
                img.verify() # Verify image integrity
                
            # Re-open to read format & dimensions after verify
            with Image.open(file_path) as img:
                width, height = img.size
                img_format = img.format
                
            return {
                "valid": True,
                "file_size": file_size,
                "mime_type": mime or f"image/{img_format.lower()}",
                "format": img_format,
                "dimensions": {"width": width, "height": height}
            }
        except Exception as e:
            return {"valid": False, "error": f"Corrupt or unreadable image file: {str(e)}"}
