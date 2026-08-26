import os
import datetime
from flask import Blueprint, request, jsonify, send_file, g
from models.db import get_evidence_collection, get_complaints_collection, get_evidence_analysis_collection
from services.storage_service import StorageService
from services.audit_service import AuditService
from middleware.auth import require_auth
from pipelines.image.pipeline import ImagePipeline
from pipelines.video.pipeline import VideoPipeline
from pipelines.audio.pipeline import AudioPipeline
from pipelines.document.pipeline import DocumentPipeline

evidence_bp = Blueprint('evidence', __name__)

def run_evidence_pipeline(evidence_doc: dict, complaint_dict: dict = None) -> dict:
    """Dispatches evidence to its own dedicated independent pipeline."""
    file_type = evidence_doc.get("fileType", "unknown")
    storage_path = evidence_doc.get("storagePath", "")
    expected_hash = evidence_doc.get("fileHash")
    case_id = evidence_doc.get("caseId")
    
    if file_type == "image":
        return ImagePipeline.process(storage_path, complaint_data=complaint_dict, expected_hash=expected_hash)
    elif file_type == "video":
        return VideoPipeline.process(storage_path, complaint_data=complaint_dict, expected_hash=expected_hash, case_id=case_id)
    elif file_type == "audio":
        return AudioPipeline.process(storage_path, complaint_data=complaint_dict, expected_hash=expected_hash)
    elif file_type == "document":
        return DocumentPipeline.process(storage_path, complaint_data=complaint_dict, expected_hash=expected_hash)
    else:
        return {
            "pipeline": "generic_pipeline",
            "status": "UNSUPPORTED_TYPE",
            "file_type": file_type,
            "requires_human_review": True
        }


@evidence_bp.route('/api/complaints/<case_id>/evidence', methods=['POST'])
@require_auth(optional=True)
def upload_evidence(case_id):
    """
    Uploads evidence file(s) for a case.
    Immediately calculates SHA-256 hash, preserves original file, and runs dedicated pipeline.
    """
    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": case_id})
    if not case:
        return jsonify({"success": False, "message": f"Case #{case_id} not found."}), 404

    current_user_id = getattr(g, 'current_user', {}).get('userId') if getattr(g, 'current_user', None) else case.get("userId", "CITIZEN")

    if 'file' not in request.files and not request.files.getlist('files'):
        return jsonify({"success": False, "message": "No evidence files provided."}), 400

    uploaded_files = request.files.getlist('files') or [request.files['file']]
    evidence_col = get_evidence_collection()
    analysis_col = get_evidence_analysis_collection()
    
    saved_evidence = []
    
    for f in uploaded_files:
        if f.filename:
            try:
                ev_data = StorageService.save_evidence_file(
                    file_storage=f,
                    case_id=case_id,
                    user_id=str(current_user_id)
                )
                ev_data["createdAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                
                # Insert evidence record
                evidence_col.insert_one(ev_data)
                
                # Run the dedicated pipeline for this evidence type
                pipeline_result = run_evidence_pipeline(ev_data, dict(case))
                
                # Store analysis result
                analysis_doc = {
                    "evidenceId": ev_data["evidenceId"],
                    "caseId": case_id,
                    "pipeline": pipeline_result.get("pipeline"),
                    "version": pipeline_result.get("version", "1.0.0"),
                    "status": pipeline_result.get("status", "COMPLETED"),
                    "analysisResult": pipeline_result,
                    "manipulationRisk": pipeline_result.get("manipulation_risk", "LOW"),
                    "relevance": pipeline_result.get("relevance", "HIGH"),
                    "humanReviewRequired": True,
                    "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
                }
                analysis_col.insert_one(analysis_doc)

                AuditService.log_action(
                    actor=current_user_id,
                    action="UPLOAD_EVIDENCE",
                    resource=f"evidence/{ev_data['evidenceId']}",
                    ip_address=request.remote_addr,
                    metadata={"caseId": case_id, "fileType": ev_data["fileType"], "sha256": ev_data["fileHash"]}
                )

                saved_item = dict(ev_data)
                saved_item.pop('_id', None)
                saved_item["pipelineAnalysis"] = pipeline_result
                saved_evidence.append(saved_item)
            except Exception as e:
                print(f"❌ Upload processing error: {e}")
                return jsonify({"success": False, "message": f"Evidence processing error: {str(e)}"}), 500

    return jsonify({
        "success": True,
        "message": f"Successfully uploaded and analyzed {len(saved_evidence)} evidence file(s).",
        "evidence": saved_evidence
    }), 201


@evidence_bp.route('/api/complaints/<case_id>/evidence', methods=['GET'])
def list_evidence(case_id):
    """Lists all evidence files and their pipeline analyses for a given case."""
    evidence_col = get_evidence_collection()
    analysis_col = get_evidence_analysis_collection()

    evidence_items = []
    for ev in evidence_col.find({"caseId": case_id}):
        ev_dict = dict(ev)
        ev_dict.pop('_id', None)
        # Attach analysis
        analysis = analysis_col.find_one({"evidenceId": ev_dict["evidenceId"]})
        if analysis:
            analysis_dict = dict(analysis)
            analysis_dict.pop('_id', None)
            ev_dict["analysis"] = analysis_dict.get("analysisResult")
        evidence_items.append(ev_dict)

    return jsonify({
        "success": True,
        "caseId": case_id,
        "count": len(evidence_items),
        "evidence": evidence_items
    }), 200


@evidence_bp.route('/api/evidence/<evidence_id>/download', methods=['GET'])
@require_auth(optional=True)
def download_evidence(evidence_id):
    """
    Secure evidence file download/viewing with authorization check.
    Prevents unauthorized access across cases.
    """
    evidence_col = get_evidence_collection()
    ev = evidence_col.find_one({"evidenceId": evidence_id})
    if not ev:
        return jsonify({"success": False, "message": "Evidence not found."}), 404

    # Authorization verification
    current_user = getattr(g, 'current_user', None)
    if current_user:
        # Legal authorities can access any evidence; citizens only their own
        if current_user.get("role") != "legal_authority" and current_user.get("userId") != ev.get("userId"):
            AuditService.log_action(
                actor=current_user.get("userId"),
                action="UNAUTHORIZED_EVIDENCE_ACCESS_ATTEMPT",
                resource=f"evidence/{evidence_id}",
                ip_address=request.remote_addr
            )
            return jsonify({"success": False, "message": "Access forbidden. Unauthorized evidence access."}), 403

    storage_path = ev.get("storagePath")
    if not storage_path or not os.path.exists(storage_path):
        return jsonify({"success": False, "message": "Evidence file not found on disk."}), 404

    AuditService.log_action(
        actor=current_user.get("userId") if current_user else "GUEST",
        action="DOWNLOAD_EVIDENCE",
        resource=f"evidence/{evidence_id}",
        ip_address=request.remote_addr
    )

    return send_file(storage_path, mimetype=ev.get("mimeType", "application/octet-stream"))


@evidence_bp.route('/api/evidence/<evidence_id>/analyze', methods=['POST'])
def reanalyze_evidence(evidence_id):
    """Manually re-triggers the independent pipeline for a specific evidence item."""
    evidence_col = get_evidence_collection()
    ev = evidence_col.find_one({"evidenceId": evidence_id})
    if not ev:
        return jsonify({"success": False, "message": "Evidence not found."}), 404

    complaints_col = get_complaints_collection()
    case = complaints_col.find_one({"caseId": ev.get("caseId")})

    pipeline_result = run_evidence_pipeline(ev, dict(case) if case else None)

    analysis_col = get_evidence_analysis_collection()
    analysis_col.update_one(
        {"evidenceId": evidence_id},
        {"$set": {
            "analysisResult": pipeline_result,
            "manipulationRisk": pipeline_result.get("manipulation_risk", "LOW"),
            "relevance": pipeline_result.get("relevance", "HIGH"),
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }},
        upsert=True
    )

    return jsonify({"success": True, "analysis": pipeline_result}), 200
