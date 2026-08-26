import datetime
from pipelines.complaint.schemas import ComplaintSchema
from pipelines.complaint.extractor import ComplaintExtractor
from pipelines.complaint.analyzer import ComplaintAnalyzer

class ComplaintPipeline:
    PIPELINE_NAME = "complaint_pipeline"
    PIPELINE_VERSION = "1.0.0"

    @classmethod
    def process(cls, complaint_dict: dict) -> dict:
        """
        Dedicated Independent Complaint Analysis Pipeline.
        
        Responsibilities:
        - Extract Case Category, Incident narrative, Mentioned Dates/Times, Locations
        - Map to legal and statutory frameworks (BNS / IPC / Special Acts)
        - Identify mentioned evidence types
        - Detect missing facts and calculate completeness
        """
        if not complaint_dict:
            return {
                "pipeline": cls.PIPELINE_NAME,
                "version": cls.PIPELINE_VERSION,
                "status": "FAILED",
                "error": "Complaint data payload is empty.",
                "requires_human_review": True
            }

        extracted = ComplaintExtractor.extract_structured_elements(complaint_dict)
        analysis = ComplaintAnalyzer.evaluate_completeness(complaint_dict, extracted)

        category = complaint_dict.get("category", "General Complaint")
        desc = complaint_dict.get("description", "")
        full_name = complaint_dict.get("fullName", "")

        return {
            "pipeline": cls.PIPELINE_NAME,
            "version": cls.PIPELINE_VERSION,
            "status": "COMPLETED",
            "category": category,
            "incident": {
                "summary": desc[:200] + ("..." if len(desc) > 200 else ""),
                "full_description": desc,
                "dates_mentioned": extracted["dates"],
                "times_mentioned": extracted["times"],
                "locations_mentioned": extracted["locations"]
            },
            "parties": {
                "complainant": full_name,
                "contact": complaint_dict.get("mobile", ""),
                "id_type": complaint_dict.get("idType", "Aadhaar Card")
            },
            "claims": analysis["claims"],
            "mentioned_evidence": extracted["mentioned_evidence"],
            "statutory_matches": extracted["statutory_matches"],
            "missing_information": analysis["missing_information"],
            "completeness_score": analysis["completeness_score"],
            "requires_human_review": True,
            "legal_disclaimer": "Automated complaint narrative extraction. Does not establish legal liability or guilt.",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
