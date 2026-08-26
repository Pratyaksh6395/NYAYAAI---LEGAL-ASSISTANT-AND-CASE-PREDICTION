import os
import re
import uuid
import mimetypes
from pathlib import Path
from werkzeug.utils import secure_filename
from config import Config
from services.hash_service import HashService

class StorageService:
    @staticmethod
    def get_upload_dir(case_id: str) -> Path:
        """Get or create sanitized case upload folder."""
        safe_case_id = re.sub(r'[^a-zA-Z0-9_-]', '_', case_id)
        case_dir = Path(Config.UPLOAD_FOLDER) / safe_case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        
        # Also create a derived working directory for extracted frames/audio
        derived_dir = case_dir / 'derived'
        derived_dir.mkdir(parents=True, exist_ok=True)
        
        return case_dir

    @staticmethod
    def detect_file_type(filename: str, mime_type: str = None) -> str:
        """Classify file into image, video, audio, or document."""
        ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
        
        if ext in Config.ALLOWED_EXTENSIONS['image'] or (mime_type and mime_type.startswith('image/')):
            return 'image'
        elif ext in Config.ALLOWED_EXTENSIONS['video'] or (mime_type and mime_type.startswith('video/')):
            return 'video'
        elif ext in Config.ALLOWED_EXTENSIONS['audio'] or (mime_type and mime_type.startswith('audio/')):
            return 'audio'
        elif ext in Config.ALLOWED_EXTENSIONS['document'] or (mime_type and ('pdf' in mime_type or 'document' in mime_type or 'text' in mime_type)):
            return 'document'
        return 'unknown'

    @staticmethod
    def save_evidence_file(file_storage, case_id: str, user_id: str) -> dict:
        """
        Securely saves uploaded evidence file without altering original bytes.
        Computes SHA-256 hash immediately.
        """
        original_name = file_storage.filename or "evidence_file"
        safe_name = secure_filename(original_name)
        if not safe_name:
            safe_name = f"file_{uuid.uuid4().hex[:8]}"
            
        ext = safe_name.rsplit('.', 1)[-1].lower() if '.' in safe_name else 'bin'
        evidence_id = f"EVD-{uuid.uuid4().hex[:8].upper()}"
        
        storage_filename = f"{evidence_id}_{safe_name}"
        case_dir = StorageService.get_upload_dir(case_id)
        file_path = case_dir / storage_filename
        
        # Save file directly
        file_storage.save(str(file_path))
        
        # Calculate SHA-256 hash
        file_hash = HashService.calculate_file_sha256(str(file_path))
        file_size = os.path.getsize(str(file_path))
        mime_type = mimetypes.guess_type(str(file_path))[0] or file_storage.mimetype or 'application/octet-stream'
        file_type = StorageService.detect_file_type(safe_name, mime_type)
        
        return {
            "evidenceId": evidence_id,
            "caseId": case_id,
            "userId": user_id,
            "originalName": original_name,
            "filename": storage_filename,
            "fileType": file_type,
            "mimeType": mime_type,
            "fileSize": file_size,
            "fileHash": file_hash,
            "hashAlgorithm": "SHA-256",
            "storagePath": str(file_path),
            "isDerived": False
        }
