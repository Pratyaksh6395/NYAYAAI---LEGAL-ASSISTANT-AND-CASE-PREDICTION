import os
import datetime
from services.hash_service import HashService
from pipelines.image.validator import ImageValidator
from pipelines.image.metadata import ImageMetadataExtractor
from pipelines.image.manipulation import ImageManipulationDetector
from pipelines.image.analyzer import ImageContentAnalyzer

class ImagePipeline:
    PIPELINE_NAME = "image_pipeline"
    PIPELINE_VERSION = "1.0.0"

    @classmethod
    def process(cls, file_path: str, complaint_data: dict = None, expected_hash: str = None) -> dict:
        """
        Independent Image Evidence Processing Pipeline.
        
        Steps:
        1. File Validation
        2. Cryptographic SHA-256 Hashing & Verification
        3. Metadata Extraction (EXIF/GPS/Device/Software)
        4. Manipulation Risk Indicators & ELA
        5. Visual Content & Relevance Analysis
        """
        # Step 1: Validation
        val_res = ImageValidator.validate(file_path)
        if not val_res.get("valid"):
            return {
                "pipeline": cls.PIPELINE_NAME,
                "version": cls.PIPELINE_VERSION,
                "status": "FAILED",
                "error": val_res.get("error"),
                "requires_human_review": True,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
            }

        # Step 2: SHA-256 Hash Verification
        computed_hash = HashService.calculate_file_sha256(file_path)
        hash_verified = (computed_hash == expected_hash) if expected_hash else True

        # Step 3: Metadata Extraction
        metadata = ImageMetadataExtractor.extract(file_path)

        # Step 4: Manipulation Analysis
        manip_res = ImageManipulationDetector.evaluate(file_path, metadata)

        # Step 5: Content & Relevance
        complaint_text = complaint_data.get("description", "") if complaint_data else ""
        keywords = complaint_text.lower().split() if complaint_text else []
        content_res = ImageContentAnalyzer.analyze(file_path, keywords)

        # Build anomalies list
        anomalies = []
        if manip_res["manipulation_risk"] != "LOW":
            anomalies.extend(manip_res["indicators"])
        if metadata.get("software_editor"):
            anomalies.append(f"Editing software metadata detected: {metadata['software_editor']}")

        return {
            "pipeline": cls.PIPELINE_NAME,
            "version": cls.PIPELINE_VERSION,
            "status": "COMPLETED",
            "integrity": {
                "hash": computed_hash,
                "hash_algorithm": "SHA-256",
                "hash_verified": hash_verified
            },
            "file_info": {
                "format": val_res.get("format"),
                "mime_type": val_res.get("mime_type"),
                "file_size": val_res.get("file_size"),
                "dimensions": val_res.get("dimensions")
            },
            "metadata": metadata,
            "content_analysis": content_res,
            "manipulation_risk": manip_res["manipulation_risk"],
            "manipulation_indicators": manip_res["indicators"],
            "relevance": content_res.get("relevance_score", "HIGH"),
            "anomalies": anomalies,
            "requires_human_review": True,
            "legal_disclaimer": "AI-assisted preliminary evidence assessment. Requires review by authorized judicial personnel.",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
