from functools import wraps
from flask import jsonify, g

def require_role(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = getattr(g, 'current_user', None)
            if not user:
                return jsonify({"success": False, "message": "Authentication required."}), 401
                
            user_role = user.get("role", "citizen")
            if user_role not in allowed_roles:
                return jsonify({
                    "success": False, 
                    "message": f"Access forbidden. Requires one of roles: {', '.join(allowed_roles)}"
                }), 403
                
            return f(*args, **kwargs)
        return decorated
    return decorator
