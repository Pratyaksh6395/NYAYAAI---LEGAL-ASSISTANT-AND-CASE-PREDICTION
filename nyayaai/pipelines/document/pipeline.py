import os
import datetime
from services.hash_service import HashService
from pipelines.document.validator import DocumentValidator
from pipelines.document.extractor import DocumentTextExtractor
from pipelines.document.analyzer import DocumentEntityAnalyzer

class DocumentPipeline:
    PIPELINE_NAME = "document_pipeline"
    PIPELINE_VERSION = "1.0.0"

    @classmethod
    def process(cls, file_path: str, complaint_data: dict = None, expected_hash: str = None) -> dict:
        """
        Independent Document Evidence Processing Pipeline.
        
        Steps:
        1. File Validation
        2. Cryptographic SHA-256 Hashing & Verification
        3. Text Extraction (PDF/DOCX/TXT) with OCR fallback
        4. Legal Entity & Section Extraction (Names, Dates, Locations, FIR/Case Nos)
        5. Consistency & Anomaly Check against Complaint
        """
        # Step 1: Validation
        val_res = DocumentValidator.validate(file_path)
        if not val_res.get("valid"):
            return {
                "pipeline": cls.PIPELINE_NAME,
                "version": cls.PIPELINE_VERSION,
                "status": "FAILED",
                "error": val_res.get("error"),
                "requires_human_review": True,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
            }

        # Step 2: SHA-256 Hashing
        computed_hash = HashService.calculate_file_sha256(file_path)
        hash_verified = (computed_hash == expected_hash) if expected_hash else True

        # Step 3: Text Extraction
        extract_res = DocumentTextExtractor.extract_text(file_path)
        raw_text = extract_res.get("content", "")

        # Step 4 & 5: Entity Extraction & Analysis
        analysis_res = DocumentEntityAnalyzer.analyze(raw_text, complaint_data=complaint_data)

        return {
            "pipeline": cls.PIPELINE_NAME,
            "version": cls.PIPELINE_VERSION,
            "status": "COMPLETED",
            "integrity": {
                "hash": computed_hash,
                "hash_algorithm": "SHA-256",
                "hash_verified": hash_verified
            },
            "document_type": val_res.get("document_type", "DOC"),
            "text_extracted": extract_res.get("text_extracted", False),
            "word_count": extract_res.get("word_count", 0),
            "page_count": extract_res.get("page_count", 1),
            "entities": analysis_res.get("entities", []),
            "dates": analysis_res.get("dates", []),
            "locations": analysis_res.get("locations", []),
            "statutory_references": analysis_res.get("statutory_references", []),
            "monetary_amounts": analysis_res.get("monetary_amounts", []),
            "case_references": analysis_res.get("case_references", []),
            "relevance": analysis_res.get("relevance", "HIGH"),
            "inconsistencies": analysis_res.get("inconsistencies", []),
            "requires_human_review": True,
            "legal_disclaimer": "AI-assisted document assessment. Official records must be verified by judicial authorities.",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
