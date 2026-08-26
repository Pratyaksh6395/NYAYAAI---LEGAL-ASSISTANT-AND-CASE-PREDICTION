import uuid
import datetime
from flask import Blueprint, request, jsonify, g
from models.db import get_hearings_collection, get_complaints_collection, get_notifications_collection
from services.audit_service import AuditService
from middleware.auth import require_auth

hearing_bp = Blueprint('hearing', __name__)

@hearing_bp.route('/api/hearings', methods=['POST'])
@require_auth(optional=True)
def schedule_hearing():
    """
    Schedules an authority-managed simulated court hearing for a case.
    """
    data = request.get_json() or {}
    case_id = data.get('caseId')
    hearing_date = data.get('hearingDate') or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M')
    mode = data.get('mode') or 'Virtual Video Conference (District Court Meerut)'
    court_room = data.get('courtRoom') or 'Virtual Court Bench 2 / Room 104'
    judge_notes = data.get('judgeNotes') or 'Both parties directed to present original documents.'

    if not case_id:
        return jsonify({"success": False, "message": "Case ID is required."}), 400

    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    if not case:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404

    hearing_id = f"HRG-{uuid.uuid4().hex[:6].upper()}"
    hearing_doc = {
        "hearingId": hearing_id,
        "caseId": case_id,
        "hearingDate": hearing_date,
        "mode": mode,
        "courtRoom": court_room,
        "status": "SCHEDULED",
        "judgeNotes": judge_notes,
        "assignedJudge": "Hon'ble Judge Mittal (Service ID: J-MRT-2026)",
        "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    hearings_col = get_hearings_collection()
    hearings_col.insert_one(hearing_doc)

    # Update case status
    complaints_col.update_one(
        {"caseId": case_id},
        {"$set": {"status": f"Hearing Scheduled: {hearing_date}"}}
    )

    # Create citizen notification
    notifications_col = get_notifications_collection()
    notifications_col.insert_one({
        "caseId": case_id,
        "title": "⚖️ Court Hearing Notice",
        "message": f"Hearing scheduled for Case #{case_id} on {hearing_date} via {mode}.",
        "type": "HEARING_SCHEDULED",
        "read": False,
        "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
    })

    AuditService.log_action(
        actor="LEGAL_AUTHORITY",
        action="SCHEDULE_HEARING",
        resource=f"hearing/{hearing_id}",
        ip_address=request.remote_addr,
        metadata={"caseId": case_id, "hearingDate": hearing_date}
    )

    hearing_doc.pop('_id', None)
    return jsonify({
        "success": True,
        "message": "Hearing successfully scheduled.",
        "hearing": hearing_doc
    }), 201


@hearing_bp.route('/api/hearings', methods=['GET'])
def list_hearings():
    """Lists all scheduled court hearings."""
    hearings_col = get_hearings_collection()
    hearings = []
    for h in hearings_col.find().sort("createdAt", -1):
        h_dict = dict(h)
        h_dict.pop('_id', None)
        hearings.append(h_dict)

    return jsonify({"success": True, "count": len(hearings), "hearings": hearings}), 200


@hearing_bp.route('/api/hearings/<case_id>', methods=['GET'])
def get_case_hearings(case_id):
    """Retrieves hearings for a specific case."""
    hearings_col = get_hearings_collection()
    hearings = []
    for h in hearings_col.find({"caseId": case_id}):
        h_dict = dict(h)
        h_dict.pop('_id', None)
        hearings.append(h_dict)

    return jsonify({"success": True, "caseId": case_id, "hearings": hearings}), 200
