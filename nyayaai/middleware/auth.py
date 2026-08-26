from functools import wraps
from flask import request, jsonify, g
from services.auth_service import AuthService

def require_auth(optional=False):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            token = None
            
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ", 1)[1]
            elif "token" in request.args:
                token = request.args.get("token")
            elif "jwt_token" in request.cookies:
                token = request.cookies.get("jwt_token")
                
            if not token:
                if optional:
                    g.current_user = None
                    return f(*args, **kwargs)
                return jsonify({"success": False, "message": "Authentication required. Missing token."}), 401
                
            payload = AuthService.decode_token(token)
            if "error" in payload:
                if optional:
                    g.current_user = None
                    return f(*args, **kwargs)
                return jsonify({"success": False, "message": payload["error"]}), 401
                
            g.current_user = {
                "userId": payload.get("sub"),
                "role": payload.get("role", "citizen"),
                "name": payload.get("name", "")
            }
            return f(*args, **kwargs)
        return decorated
    return decorator
