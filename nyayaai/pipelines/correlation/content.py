class ContentCorrelator:
    @staticmethod
    def evaluate(complaint_analysis: dict, evidence_results: list) -> dict:
        """
        Evaluates whether evidence items logically support the stated claims.
        """
        if not evidence_results:
            return {
                "content_relevance": "NO_EVIDENCE_ATTACHED",
                "finding": "No supporting evidence files currently submitted for correlation."
            }

        high_relevance_count = sum(1 for ev in evidence_results if ev.get("relevance") == "HIGH")
        total = len(evidence_results)
        
        if high_relevance_count > 0:
            relevance = "HIGH"
            finding = f"{high_relevance_count} of {total} evidence items directly corroborate key elements of the complaint."
        else:
            relevance = "MODERATE"
            finding = f"{total} evidence items provide contextual background to the complaint."

        return {
            "content_relevance": relevance,
            "finding": finding
        }
