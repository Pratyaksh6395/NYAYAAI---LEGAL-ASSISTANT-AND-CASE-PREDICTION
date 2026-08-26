import datetime
from flask import Blueprint, request, jsonify, g
from models.db import get_complaints_collection, get_hearings_collection, get_case_assessments_collection, get_notifications_collection
from services.audit_service import AuditService
from middleware.auth import require_auth

case_bp = Blueprint('case', __name__)

@case_bp.route('/api/cases/update-status', methods=['PUT'])
def update_case_status():
    """
    Updates status of a case (e.g. Approved & Verdict Passed, Call For Hearing, Notice Issued).
    """
    data = request.get_json() or {}
    case_id = data.get('caseId')
    status = data.get('status')
    notes = data.get('notes', '')

    if not case_id or not status:
        return jsonify({"success": False, "message": "Case ID and Status are required."}), 400

    complaints_col = get_complaints_collection()
    res = complaints_col.update_one(
        {"caseId": case_id},
        {"$set": {
            "status": status,
            "judicialNotes": notes,
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }}
    )

    if getattr(res, 'matched_count', 0) == 0 and getattr(res, 'modified_count', 0) == 0:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404

    # Create citizen notification
    notifications_col = get_notifications_collection()
    notifications_col.insert_one({
        "caseId": case_id,
        "title": f"Status Update: {status}",
        "message": f"Your case #{case_id} has been updated to '{status}' by Hon'ble Magistrate.",
        "type": "STATUS_UPDATE",
        "read": False,
        "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
    })

    AuditService.log_action(
        actor="LEGAL_AUTHORITY",
        action="UPDATE_CASE_STATUS",
        resource=f"case/{case_id}",
        ip_address=request.remote_addr,
        metadata={"newStatus": status}
    )

    return jsonify({
        "success": True,
        "message": "Case status updated successfully!",
        "caseId": case_id,
        "newStatus": status
    }), 200


@case_bp.route('/api/cases/<case_id>/track', methods=['GET'])
def track_case_status(case_id):
    """
    Live Case Tracking Endpoint for Citizens.
    Returns:
    - Case Metadata
    - Current Status
    - Dynamic Timeline (Filed -> Verification -> AI Assessment -> Judicial Hearing / Verdict)
    - Scheduled Hearings
    - Preliminary AI Assessment summary
    """
    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    if not case:
        return jsonify({"success": False, "message": f"No case found with ID: {case_id}"}), 404

    case_dict = dict(case)
    case_dict.pop('_id', None)

    # Get hearings
    hearings_col = get_hearings_collection()
    hearings = list(hearings_col.find({"caseId": case_id}))
    for h in hearings:
        h.pop('_id', None)

    # Get Assessment
    assess_col = get_case_assessments_collection()
    assessment = assess_col.find_one({"caseId": case_id})
    if assessment:
        assessment = dict(assessment)
        assessment.pop('_id', None)

    # Compute timeline stages
    status = case_dict.get("status", "")
    timeline = [
        {"stage": "FILED", "title": "Filed / दर्ज", "completed": True, "date": case_dict.get("createdAt")},
        {"stage": "VERIFY", "title": "Verification & Evidence Analysis / जांच", "completed": True, "active": "Under Review" in status},
        {"stage": "HEARING", "title": "Hearing / सुनवाई", "completed": bool(hearings), "active": "Hearing" in status},
        {"stage": "VERDICT", "title": "Judicial Verdict / फैसला", "completed": "Approved" in status or "Verdict" in status, "active": "Approved" in status}
    ]

    return jsonify({
        "success": True,
        "case": case_dict,
        "timeline": timeline,
        "hearings": hearings,
        "assessmentSummary": assessment.get("preliminaryAssessment") if assessment else None,
        "routingRecommendation": assessment.get("routingRecommendation") if assessment else None
    }), 200
