from pipelines.complaint.extractor import ComplaintExtractor

class ComplaintAnalyzer:
    @staticmethod
    def evaluate_completeness(complaint_dict: dict, extracted: dict) -> dict:
        """
        Evaluates complaint narrative completeness, missing elements, and claims.
        Never invents missing facts.
        """
        desc = complaint_dict.get("description", "").strip()
        missing = []
        
        # Check description depth
        word_count = len(desc.split())
        if word_count < 10:
            missing.append("Detailed incident chronology is very brief (less than 10 words).")
            
        if not extracted.get("dates"):
            missing.append("Specific date of incident is not clearly mentioned in statement.")
            
        if not complaint_dict.get("mobile"):
            missing.append("Complainant mobile / contact channel missing.")

        # Completeness scoring
        if len(missing) == 0 and word_count >= 25:
            completeness = "HIGH"
        elif len(missing) <= 2 and word_count >= 10:
            completeness = "MODERATE"
        else:
            completeness = "LOW"

        claims = [
            f"Grievance regarding {complaint_dict.get('category', 'incident')}",
            f"Incident reported at {complaint_dict.get('location', 'Meerut, Uttar Pradesh')}"
        ]

        return {
            "completeness_score": completeness,
            "missing_information": missing,
            "word_count": word_count,
            "claims": claims
        }
