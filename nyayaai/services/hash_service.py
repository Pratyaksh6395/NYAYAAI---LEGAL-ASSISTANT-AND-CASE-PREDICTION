import hashlib
import os
import bcrypt

class HashService:
    @staticmethod
    def calculate_file_sha256(filepath_or_stream):
        """
        Calculates SHA-256 hash of a file path or readable stream.
        Reads in 64KB chunks to efficiently handle large evidence files.
        """
        hasher = hashlib.sha256()
        
        if isinstance(filepath_or_stream, str):
            with open(filepath_or_stream, 'rb') as f:
                while chunk := f.read(65536):
                    hasher.update(chunk)
        elif hasattr(filepath_or_stream, 'read'):
            # Stream/BytesIO/FileStorage
            pos = filepath_or_stream.tell() if hasattr(filepath_or_stream, 'tell') else None
            while chunk := filepath_or_stream.read(65536):
                hasher.update(chunk)
            if pos is not None and hasattr(filepath_or_stream, 'seek'):
                filepath_or_stream.seek(pos)
        else:
            hasher.update(bytes(filepath_or_stream))
            
        return hasher.hexdigest()

    @staticmethod
    def hash_password(password: str) -> str:
        """Secure bcrypt password hashing."""
        try:
            salt = bcrypt.gensalt(rounds=12)
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            return hashed.decode('utf-8')
        except Exception:
            # Fallback to PBKDF2-HMAC-SHA256 if bcrypt encounters environment issue
            salt = os.urandom(16)
            kdf = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
            return f"pbkdf2_sha256${salt.hex()}${kdf.hex()}"

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify password against stored hash."""
        if not password or not password_hash:
            return False
        try:
            if password_hash.startswith("pbkdf2_sha256$"):
                _, salt_hex, kdf_hex = password_hash.split("$")
                salt = bytes.fromhex(salt_hex)
                test_kdf = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
                return test_kdf.hex() == kdf_hex
            return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except Exception:
            return False
