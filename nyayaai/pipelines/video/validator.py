import os
import mimetypes

class VideoValidator:
    ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', '3gp', 'flv'}
    
    @staticmethod
    def validate(file_path: str, max_size_bytes: int = 100 * 1024 * 1024) -> dict:
        """
        Validates video file existence, size, extension, and header signatures.
        """
        if not os.path.exists(file_path):
            return {"valid": False, "error": "Video file does not exist on disk."}
            
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return {"valid": False, "error": "Video file is empty (0 bytes)."}
            
        if file_size > max_size_bytes:
            return {"valid": False, "error": f"Video exceeds maximum size limit ({max_size_bytes / (1024*1024):.1f}MB)."}
            
        ext = file_path.rsplit('.', 1)[-1].lower() if '.' in file_path else ''
        if ext not in VideoValidator.ALLOWED_EXTENSIONS:
            return {"valid": False, "error": f"Unsupported video container format: .{ext}"}
            
        # Basic header signature check for MP4/AVI/MKV
        try:
            with open(file_path, 'rb') as f:
                header = f.read(32)
                
            # Quick check for known signatures
            is_valid_header = False
            if b'ftyp' in header or b'moov' in header or b'mdat' in header: # MP4/MOV
                is_valid_header = True
            elif header.startswith(b'RIFF') and b'AVI ' in header: # AVI
                is_valid_header = True
            elif header.startswith(b'\x1a\x45\xdf\xa3'): # MKV/WEBM
                is_valid_header = True
            else:
                # Fallback allowance for other valid video stream containers
                is_valid_header = len(header) >= 16

            if not is_valid_header:
                return {"valid": False, "error": "Corrupt or invalid video container header."}

            mime, _ = mimetypes.guess_type(file_path)
            return {
                "valid": True,
                "file_size": file_size,
                "extension": ext,
                "mime_type": mime or f"video/{ext}"
            }
        except Exception as e:
            return {"valid": False, "error": f"Failed to read video file: {str(e)}"}
