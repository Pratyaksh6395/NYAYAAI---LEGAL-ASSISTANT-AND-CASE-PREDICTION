import datetime
from flask import Blueprint, request, jsonify
from models.db import (
    get_complaints_collection, 
    get_evidence_collection, 
    get_evidence_analysis_collection,
    get_complaint_analysis_collection,
    get_correlation_analysis_collection,
    get_case_assessments_collection
)
from pipelines.complaint.pipeline import ComplaintPipeline
from pipelines.correlation.pipeline import CorrelationPipeline
from pipelines.assessment.pipeline import AssessmentPipeline
from pipelines.routing.pipeline import RoutingPipeline
from services.audit_service import AuditService

assessment_bp = Blueprint('assessment', __name__)

@assessment_bp.route('/api/complaints/<case_id>/assessment', methods=['POST'])
def generate_assessment(case_id):
    """
    Executes full multi-pipeline synthesis:
    1. Retrieve or run Complaint Pipeline
    2. Retrieve all Evidence Pipeline results
    3. Run Correlation Pipeline
    4. Run Preliminary Assessment Pipeline
    5. Run Routing Pipeline
    """
    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    if not case:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404

    # 1. Complaint Pipeline
    complaint_analysis_col = get_complaint_analysis_collection()
    c_analysis_record = complaint_analysis_col.find_one({"caseId": case_id})
    if c_analysis_record and "complaintAnalysis" in c_analysis_record:
        complaint_analysis = c_analysis_record["complaintAnalysis"]
    else:
        complaint_analysis = ComplaintPipeline.process(dict(case))
        complaint_analysis_col.update_one(
            {"caseId": case_id},
            {"$set": {"caseId": case_id, "complaintAnalysis": complaint_analysis}},
            upsert=True
        )

    # 2. Gather Evidence Pipeline results
    evidence_analysis_col = get_evidence_analysis_collection()
    ev_analyses = []
    for ev_record in evidence_analysis_col.find({"caseId": case_id}):
        if "analysisResult" in ev_record:
            ev_analyses.append(ev_record["analysisResult"])

    # 3. Correlation Pipeline
    correlation_result = CorrelationPipeline.process(
        complaint_analysis=complaint_analysis,
        evidence_results=ev_analyses
    )
    correlation_col = get_correlation_analysis_collection()
    correlation_col.update_one(
        {"caseId": case_id},
        {"$set": {
            "caseId": case_id,
            "correlationAnalysis": correlation_result,
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }},
        upsert=True
    )

    # 4. Preliminary Case Assessment Pipeline
    assessment_result = AssessmentPipeline.process(
        complaint_analysis=complaint_analysis,
        evidence_results=ev_analyses,
        correlation_result=correlation_result
    )

    # 5. Routing Pipeline
    routing_result = RoutingPipeline.process(assessment_result)

    # Save final assessment & routing
    assessment_col = get_case_assessments_collection()
    final_record = {
        "caseId": case_id,
        "complaintAnalysis": complaint_analysis,
        "evidenceCount": len(ev_analyses),
        "correlationAnalysis": correlation_result,
        "preliminaryAssessment": assessment_result.get("assessment"),
        "routingRecommendation": routing_result.get("routing"),
        "humanReviewRequired": True,
        "disclaimer": "AI assists in evidence assessment; final judicial decision rests with authorized authorities.",
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    assessment_col.update_one(
        {"caseId": case_id},
        {"$set": final_record},
        upsert=True
    )

    AuditService.log_action(
        actor="SYSTEM_PIPELINE",
        action="GENERATE_CASE_ASSESSMENT",
        resource=f"assessment/{case_id}",
        ip_address=request.remote_addr
    )

    final_record.pop('_id', None)
    return jsonify({"success": True, "assessmentData": final_record}), 200


@assessment_bp.route('/api/complaints/<case_id>/assessment', methods=['GET'])
def get_assessment(case_id):
    """Retrieves existing case assessment or automatically generates one."""
    assessment_col = get_case_assessments_collection()
    record = assessment_col.find_one({"caseId": case_id})
    if record:
        record_dict = dict(record)
        record_dict.pop('_id', None)
        return jsonify({"success": True, "assessmentData": record_dict}), 200
        
    # Auto-generate if not yet generated
    return generate_assessment(case_id)
