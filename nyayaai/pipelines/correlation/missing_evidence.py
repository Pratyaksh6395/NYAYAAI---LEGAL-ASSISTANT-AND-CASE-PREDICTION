class MissingEvidenceIdentifier:
    @staticmethod
    def identify(complaint_analysis: dict, evidence_results: list) -> list:
        """
        Identifies specific claims in the complaint narrative that lack supporting evidence.
        Never concludes 'Complaint is false' -> outputs 'Potential uncorroborated claim - human verification required.'
        """
        mentioned_in_complaint = complaint_analysis.get("mentioned_evidence", [])
        attached_pipelines = set(ev.get("pipeline") for ev in evidence_results)
        missing = []
        
        mapping = {
            "Photographic / Image Evidence": "image_pipeline",
            "Video / CCTV Footage": "video_pipeline",
            "Audio Recording": "audio_pipeline",
            "Documentary Records / Receipts": "document_pipeline"
        }
        
        for ev_type, pipeline_name in mapping.items():
            if ev_type in mentioned_in_complaint and pipeline_name not in attached_pipelines:
                missing.append(f"Complaint mentions {ev_type}, but no corresponding file has been uploaded.")

        if not evidence_results:
            missing.append("No primary evidence attached to corroborate reported claims.")
            
        return missing
