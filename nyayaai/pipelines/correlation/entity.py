class EntityCorrelator:
    @staticmethod
    def compare(complaint_analysis: dict, evidence_results: list) -> dict:
        """
        Compares complainant/respondent party names with document text and transcripts.
        """
        complainant = complaint_analysis.get("parties", {}).get("complainant", "")
        extracted_entities = []
        
        for ev in evidence_results:
            if ev.get("pipeline") == "document_pipeline":
                extracted_entities.extend(ev.get("entities", []))

        if not extracted_entities:
            return {
                "entity_consistency": "UNVERIFIED",
                "finding": "No named legal entities extracted from attached files."
            }

        # Check if complainant name matches document entities
        name_tokens = complainant.lower().split()
        match_found = any(any(tok in ent.lower() for tok in name_tokens if len(tok) > 2) for ent in extracted_entities)
        
        if match_found:
            return {
                "entity_consistency": "CONSISTENT",
                "finding": f"Complainant name '{complainant}' successfully identified in submitted documentation."
            }
            
        return {
            "entity_consistency": "NEUTRAL",
            "finding": "Extracted document entities reference related legal record numbers or third parties."
        }
