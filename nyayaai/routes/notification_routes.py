from flask import Blueprint, request, jsonify, g
from models.db import get_notifications_collection
from middleware.auth import require_auth

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('/api/notifications', methods=['GET'])
@require_auth(optional=True)
def get_notifications():
    """Lists notifications for current user / case."""
    case_id = request.args.get('caseId')
    notifications_col = get_notifications_collection()
    
    query = {}
    if case_id:
        query["caseId"] = case_id

    notifications = []
    for n in notifications_col.find(query).sort("createdAt", -1).limit(20):
        n_dict = dict(n)
        n_dict.pop('_id', None)
        notifications.append(n_dict)

    return jsonify({"success": True, "count": len(notifications), "notifications": notifications}), 200
