import jwt
import datetime
from config import Config
from services.hash_service import HashService
from models.db import get_users_collection

class AuthService:
    @staticmethod
    def generate_token(user_id: str, role: str, full_name: str) -> str:
        """Generate JWT access token."""
        payload = {
            "sub": user_id,
            "role": role,
            "name": full_name,
            "iat": datetime.datetime.now(datetime.timezone.utc),
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=Config.JWT_ACCESS_TOKEN_EXPIRES_HOURS)
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")

    @staticmethod
    def decode_token(token: str) -> dict:
        """Decode and validate JWT token."""
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return {"error": "Token has expired"}
        except jwt.InvalidTokenError:
            return {"error": "Invalid token"}

    @staticmethod
    def authenticate_user(user_id: str, password: str, required_role: str = None) -> dict:
        """Authenticate user credentials."""
        users_col = get_users_collection()
        user = users_col.find_one({"userId": user_id})
        
        if not user:
            return {"success": False, "message": "Invalid User ID or Password."}
            
        # Role verification if specified
        if required_role and user.get("role") != required_role:
            return {"success": False, "message": f"Access restricted for role '{required_role}'."}
            
        # Check password hash
        if not HashService.verify_password(password, user.get("passwordHash", "")):
            return {"success": False, "message": "Invalid User ID or Password."}
            
        token = AuthService.generate_token(user["userId"], user.get("role", "citizen"), user.get("fullName", ""))
        
        return {
            "success": True,
            "token": token,
            "user": {
                "userId": user["userId"],
                "fullName": user.get("fullName", ""),
                "role": user.get("role", "citizen"),
                "serviceId": user.get("serviceId", ""),
                "mobile": user.get("mobile", "")
            }
        }

    @staticmethod
    def register_citizen(user_id: str, full_name: str, mobile: str, password: str) -> dict:
        """Register a new citizen."""
        users_col = get_users_collection()
        
        if users_col.find_one({"userId": user_id}):
            return {"success": False, "message": "User ID / Aadhaar already registered."}
            
        password_hash = HashService.hash_password(password)
        
        doc = {
            "userId": user_id,
            "fullName": full_name,
            "mobile": mobile,
            "role": "citizen",
            "serviceId": f"MRT-{user_id[-4:] if len(user_id) >= 4 else user_id}",
            "passwordHash": password_hash,
            "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
        
        users_col.insert_one(doc)
        token = AuthService.generate_token(user_id, "citizen", full_name)
        
        return {
            "success": True,
            "message": "User registered successfully!",
            "token": token,
            "user": {
                "userId": user_id,
                "fullName": full_name,
                "role": "citizen",
                "serviceId": doc["serviceId"],
                "mobile": mobile
            }
        }
