from flask import Blueprint, request, jsonify, g
from services.auth_service import AuthService
from services.audit_service import AuditService
from middleware.auth import require_auth

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    user_id = data.get('userId') or data.get('aadhaar') or data.get('mobile')
    full_name = data.get('fullName') or data.get('name')
    mobile = data.get('mobile')
    password = data.get('password')

    if not user_id or not full_name or not password:
        return jsonify({"success": False, "message": "User ID, Full Name, and Password are required."}), 400

    result = AuthService.register_citizen(user_id=str(user_id), full_name=full_name, mobile=str(mobile or ""), password=str(password))
    
    if result["success"]:
        AuditService.log_action(actor=user_id, action="REGISTER_CITIZEN", resource=f"user/{user_id}", ip_address=request.remote_addr)
        return jsonify(result), 201
    return jsonify(result), 400

@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    user_id = data.get('userId') or data.get('judgeId') or data.get('username') or data.get('aadhaar')
    password = data.get('password')
    role = data.get('role') # 'citizen' or 'legal_authority'

    if not user_id or not password:
        return jsonify({"success": False, "message": "User ID and Password are required."}), 400

    result = AuthService.authenticate_user(user_id=str(user_id).strip(), password=str(password).strip(), required_role=role)
    
    if result["success"]:
        AuditService.log_action(actor=user_id, action="LOGIN_SUCCESS", resource=f"user/{user_id}", ip_address=request.remote_addr, metadata={"role": result["user"]["role"]})
        return jsonify(result), 200
        
    AuditService.log_action(actor=str(user_id), action="LOGIN_FAILED", resource=f"user/{user_id}", ip_address=request.remote_addr)
    return jsonify(result), 401

@auth_bp.route('/api/auth/me', methods=['GET'])
@require_auth()
def get_current_user():
    return jsonify({"success": True, "user": g.current_user}), 200
