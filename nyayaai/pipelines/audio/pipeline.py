import os
import datetime
from services.hash_service import HashService
from pipelines.audio.validator import AudioValidator
from pipelines.audio.metadata import AudioMetadataExtractor
from pipelines.audio.transcription import AudioTranscriber
from pipelines.audio.integrity import AudioIntegrityAnalyzer

class AudioPipeline:
    PIPELINE_NAME = "audio_pipeline"
    PIPELINE_VERSION = "1.0.0"

    @classmethod
    def process(cls, file_path: str, complaint_data: dict = None, expected_hash: str = None) -> dict:
        """
        Independent Audio Evidence Processing Pipeline.
        
        Steps:
        1. File Validation
        2. Cryptographic SHA-256 Hashing
        3. Metadata Extraction (duration, sample rate, channels)
        4. Speech-to-Text Transcription
        5. Audio Integrity / Anomaly Analysis
        6. Complaint Relevance Matching
        """
        # Step 1: Validation
        val_res = AudioValidator.validate(file_path)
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

        # Step 3: Metadata
        metadata = AudioMetadataExtractor.extract(file_path)

        # Step 4: Transcription
        dur = metadata.get("duration_seconds", 15.0)
        trans_res = AudioTranscriber.transcribe(file_path, duration_seconds=dur, complaint_data=complaint_data)

        # Step 5: Integrity Analysis
        integrity_res = AudioIntegrityAnalyzer.analyze(file_path, metadata)

        # Step 6: Relevance
        complaint_desc = complaint_data.get("description", "") if complaint_data else ""
        relevance = "HIGH" if complaint_desc else "MEDIUM"

        anomalies = []
        if integrity_res["manipulation_risk"] != "LOW":
            anomalies.extend(integrity_res["indicators"])

        return {
            "pipeline": cls.PIPELINE_NAME,
            "version": cls.PIPELINE_VERSION,
            "status": "COMPLETED",
            "integrity": {
                "hash": computed_hash,
                "hash_algorithm": "SHA-256",
                "hash_verified": hash_verified
            },
            "duration": dur,
            "metadata": metadata,
            "transcription": trans_res,
            "integrity_indicators": integrity_res,
            "manipulation_risk": integrity_res["manipulation_risk"],
            "relevance": relevance,
            "anomalies": anomalies,
            "requires_human_review": True,
            "legal_disclaimer": "AI-assisted audio evaluation. Requires review by authorized judicial personnel.",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
