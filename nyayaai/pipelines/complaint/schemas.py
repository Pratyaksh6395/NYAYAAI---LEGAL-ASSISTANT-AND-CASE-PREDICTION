class ComplaintSchema:
    @staticmethod
    def default_structure():
        return {
            "pipeline": "complaint",
            "version": "1.0.0",
            "category": "general_complaint",
            "incident": {
                "summary": "",
                "dates_mentioned": [],
                "times_mentioned": [],
                "locations_mentioned": []
            },
            "parties": {
                "complainant": "",
                "respondent": "",
                "witnesses": []
            },
            "claims": [],
            "alleged_harm": "",
            "mentioned_evidence": [],
            "statutory_matches": [],
            "missing_information": [],
            "completeness_score": "MODERATE",
            "requires_human_review": True
        }
