import pytest
from pipelines.complaint.pipeline import ComplaintPipeline
from pipelines.correlation.pipeline import CorrelationPipeline
from pipelines.assessment.pipeline import AssessmentPipeline
from pipelines.routing.pipeline import RoutingPipeline

def test_complaint_pipeline():
    complaint_dict = {
        "fullName": "Pratyaksh Mittal",
        "mobile": "9876543210",
        "category": "Traffic Dispute",
        "description": "On 15 August 2026 at Begum Bridge Meerut, traffic officer issued incorrect challan for signal violation. Attached dashcam video and valid RC receipt.",
        "location": "Meerut, Uttar Pradesh"
    }
    res = ComplaintPipeline.process(complaint_dict)
    
    assert res["pipeline"] == "complaint_pipeline"
    assert res["status"] == "COMPLETED"
    assert res["completeness_score"] in ("MODERATE", "HIGH")
    assert len(res["statutory_matches"]) > 0
    assert "Motor Vehicles" in res["statutory_matches"][0]["act"]

def test_correlation_and_assessment():
    complaint_dict = {
        "fullName": "Pratyaksh Mittal",
        "mobile": "9876543210",
        "category": "Consumer Grievance",
        "description": "Purchased defective electronics product on 12 August 2026 with tax invoice in Meerut.",
        "location": "Meerut, Uttar Pradesh"
    }
    complaint_res = ComplaintPipeline.process(complaint_dict)

    dummy_doc_evidence = {
        "pipeline": "document_pipeline",
        "status": "COMPLETED",
        "locations": ["Meerut"],
        "dates": ["12 August 2026"],
        "entities": ["Pratyaksh Mittal"],
        "relevance": "HIGH",
        "manipulation_risk": "LOW"
    }

    correlation_res = CorrelationPipeline.process(
        complaint_analysis=complaint_res,
        evidence_results=[dummy_doc_evidence]
    )

    assert correlation_res["pipeline"] == "correlation_pipeline"
    assert correlation_res["overall_consistency"] == "HIGH"

    assessment_res = AssessmentPipeline.process(
        complaint_analysis=complaint_res,
        evidence_results=[dummy_doc_evidence],
        correlation_result=correlation_res
    )

    assert assessment_res["pipeline"] == "assessment_pipeline"
    assert assessment_res["assessment"]["case_category"] == "Consumer Grievance"
    assert assessment_res["assessment"]["human_review_required"] is True

    routing_res = RoutingPipeline.process(assessment_res)
    assert routing_res["pipeline"] == "routing_pipeline"
    assert routing_res["routing"]["recommended_route"] in ("ONLINE_RESOLUTION_REVIEW", "HUMAN_REVIEW_REQUIRED")
