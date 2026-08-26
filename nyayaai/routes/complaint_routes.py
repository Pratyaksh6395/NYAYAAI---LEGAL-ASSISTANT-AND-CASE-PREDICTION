import datetime
import random
from flask import Blueprint, request, jsonify, g
from models.db import get_complaints_collection, get_complaint_analysis_collection
from pipelines.complaint.pipeline import ComplaintPipeline
from services.audit_service import AuditService
from middleware.auth import require_auth

complaint_bp = Blueprint('complaint', __name__)

@complaint_bp.route('/api/complaints', methods=['POST'])
@complaint_bp.route('/api/cases/register', methods=['POST'])
@require_auth(optional=True)
def register_case():
    """
    Registers a new legal complaint.
    Accepts JSON or FormData. Works for both authenticated users and direct citizen portal.
    """
    if request.is_json:
        data = request.get_json() or {}
    else:
        data = request.form.to_dict()

    full_name = data.get('fullName') or data.get('applicantName')
    mobile = data.get('mobile') or data.get('applicantMobile')
    id_type = data.get('idType') or 'Aadhaar Card'
    category = data.get('category') or data.get('caseCategory') or 'General Complaint'
    description = data.get('description') or data.get('caseDesc')
    location = data.get('location') or 'Meerut, Uttar Pradesh'
    
    if not full_name or not mobile or not description:
        return jsonify({
            "success": False, 
            "message": "Required fields missing: Full Name, Mobile, or Description."
        }), 400

    current_user_id = getattr(g, 'current_user', {}).get('userId') if getattr(g, 'current_user', None) else mobile
    
    # Generate unique Case ID: NYA-MRT-XXXXYYYY
    random_suffix = random.randint(1000, 9999)
    case_id = f"NYA-MRT-{str(int(datetime.datetime.now().timestamp()))[-4:]}{random_suffix}"

    complaint_doc = {
        "caseId": case_id,
        "userId": str(current_user_id),
        "fullName": full_name.strip(),
        "mobile": mobile.strip(),
        "idType": id_type,
        "category": category,
        "description": description.strip(),
        "location": location,
        "status": "Under Review / जांच में",
        "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    complaints_col = get_complaints_collection()
    complaints_col.insert_one(complaint_doc)

    # Immediately trigger Complaint Pipeline
    complaint_analysis = ComplaintPipeline.process(complaint_doc)
    analysis_col = get_complaint_analysis_collection()
    analysis_col.update_one(
        {"caseId": case_id},
        {"$set": {
            "caseId": case_id,
            "complaintAnalysis": complaint_analysis,
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }},
        upsert=True
    )

    AuditService.log_action(
        actor=current_user_id,
        action="REGISTER_CASE",
        resource=f"case/{case_id}",
        ip_address=request.remote_addr,
        metadata={"category": category}
    )

    return jsonify({
        "success": True,
        "message": "Case registered successfully!",
        "caseId": case_id,
        "case": {
            "caseId": case_id,
            "fullName": full_name,
            "category": category,
            "status": "Under Review / जांच में"
        },
        "complaintAnalysis": complaint_analysis
    }), 201


@complaint_bp.route('/api/complaints', methods=['GET'])
@complaint_bp.route('/api/cases/all', methods=['GET'])
def list_cases():
    """Fetches all registered cases sorted by creation date."""
    complaints_col = get_complaints_collection()
    cases_cursor = complaints_col.find().sort("createdAt", -1)
    
    cases = []
    for c in cases_cursor:
        c_dict = dict(c)
        c_dict.pop('_id', None)
        cases.append(c_dict)

    return jsonify({
        "success": True,
        "count": len(cases),
        "cases": cases
    }), 200


@complaint_bp.route('/api/complaints/<case_id>', methods=['GET'])
@complaint_bp.route('/api/cases/<case_id>', methods=['GET'])
def get_case(case_id):
    """Fetches a specific case by caseId."""
    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    
    if not case:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404
        
    case_dict = dict(case)
    case_dict.pop('_id', None)
    return jsonify({"success": True, "case": case_dict}), 200


@complaint_bp.route('/api/complaints/<case_id>/analyze', methods=['POST'])
def analyze_complaint(case_id):
    """Triggers the complaint analysis pipeline for a specific case."""
    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    if not case:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404

    analysis = ComplaintPipeline.process(dict(case))
    analysis_col = get_complaint_analysis_collection()
    analysis_col.update_one(
        {"caseId": case_id},
        {"$set": {
            "caseId": case_id,
            "complaintAnalysis": analysis,
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }},
        upsert=True
    )

    return jsonify({"success": True, "analysis": analysis}), 200
