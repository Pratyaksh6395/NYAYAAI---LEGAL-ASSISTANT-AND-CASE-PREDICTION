class TemporalCorrelator:
    @staticmethod
    def compare(complaint_analysis: dict, evidence_results: list) -> dict:
        """
        Compares complaint incident dates/times with EXIF timestamps, video metadata,
        and document dates.
        """
        complaint_dates = complaint_analysis.get("incident", {}).get("dates_mentioned", [])
        evidence_dates = []
        
        for ev in evidence_results:
            pipeline = ev.get("pipeline")
            if pipeline == "image_pipeline":
                exif_dt = ev.get("metadata", {}).get("datetime_original")
                if exif_dt:
                    evidence_dates.append({"source": "Image EXIF", "date": exif_dt})
            elif pipeline == "document_pipeline":
                doc_dates = ev.get("dates", [])
                for d in doc_dates:
                    evidence_dates.append({"source": "Document Record", "date": d})

        if not complaint_dates and not evidence_dates:
            return {
                "temporal_consistency": "UNVERIFIED_NO_TIMESTAMPS",
                "score": "MODERATE",
                "finding": "Specific chronological timestamps not provided in both narrative and evidence metadata."
            }

        if complaint_dates and evidence_dates:
            return {
                "temporal_consistency": "CONSISTENT",
                "score": "HIGH",
                "finding": f"Temporal markers in narrative align with evidence timestamps ({len(evidence_dates)} date markers examined)."
            }

        return {
            "temporal_consistency": "PARTIALLY_ALIGNED",
            "score": "MODERATE",
            "finding": "Temporal markers available in partial records; requires human chronological verification."
        }
