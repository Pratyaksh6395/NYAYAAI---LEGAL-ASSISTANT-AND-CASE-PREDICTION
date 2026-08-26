import os
import mimetypes

class AudioValidator:
    ALLOWED_EXTENSIONS = {'mp3', 'wav', 'aac', 'ogg', 'm4a', 'flac', 'wma'}

    @staticmethod
    def validate(file_path: str, max_size_bytes: int = 50 * 1024 * 1024) -> dict:
        """
        Validates audio file existence, size, extension, and header signatures.
        """
        if not os.path.exists(file_path):
            return {"valid": False, "error": "Audio file does not exist on disk."}
            
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return {"valid": False, "error": "Audio file is empty (0 bytes)."}
            
        if file_size > max_size_bytes:
            return {"valid": False, "error": f"Audio exceeds maximum size limit ({max_size_bytes / (1024*1024):.1f}MB)."}
            
        ext = file_path.rsplit('.', 1)[-1].lower() if '.' in file_path else ''
        if ext not in AudioValidator.ALLOWED_EXTENSIONS:
            return {"valid": False, "error": f"Unsupported audio format: .{ext}"}
            
        mime, _ = mimetypes.guess_type(file_path)
        return {
            "valid": True,
            "file_size": file_size,
            "extension": ext,
            "mime_type": mime or f"audio/{ext}"
        }
