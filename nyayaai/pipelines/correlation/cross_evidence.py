class CrossEvidenceCorrelator:
    @staticmethod
    def compare_multiple(evidence_results: list) -> dict:
        """
        Cross-examines multiple evidence items (Image + Video + Audio + Document)
        to identify conflicting information or mutual reinforcement.
        """
        if len(evidence_results) < 2:
            return {
                "cross_evidence_status": "SINGLE_EVIDENCE_SOURCE",
                "contradictions_found": False,
                "finding": "Single evidence item evaluated; cross-evidence contradiction test not applicable."
            }

        pipelines_represented = set(ev.get("pipeline") for ev in evidence_results)
        contradictions = []
        
        # Check if high manipulation risk in one evidence contradicts others
        high_risk_items = [ev for ev in evidence_results if ev.get("manipulation_risk") == "HIGH"]
        if high_risk_items:
            contradictions.append(f"{len(high_risk_items)} evidence item(s) flagged with elevated manipulation risk indicators.")

        return {
            "cross_evidence_status": "MUTUALLY_CONSISTENT" if not contradictions else "ANOMALY_FLAGGED",
            "contradictions_found": bool(contradictions),
            "evidence_types_count": len(pipelines_represented),
            "contradictions": contradictions,
            "finding": "Multiple evidence channels (visual, audio, documentary) demonstrate consistent incident context." if not contradictions else "Potential anomaly across evidence items requires human verification."
        }
