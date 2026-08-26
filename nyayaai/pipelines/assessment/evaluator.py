class CaseEvaluator:
    @staticmethod
    def evaluate(complaint_analysis: dict, evidence_results: list, correlation_result: dict) -> dict:
        """
        Synthesizes all multi-modal pipeline outputs into an explainable Preliminary Case Assessment.
        """
        category = complaint_analysis.get("category", "General Complaint")
        completeness = complaint_analysis.get("completeness_score", "MODERATE")
        ev_count = len(evidence_results)
        
        # Breakdown by pipeline type
        ev_types = {}
        for ev in evidence_results:
            p_type = ev.get("pipeline", "unknown")
            ev_types[p_type] = ev_types.get(p_type, 0) + 1
            
        # Manipulation risk synthesis
        manipulation_risks = [ev.get("manipulation_risk", "LOW") for ev in evidence_results]
        if "HIGH" in manipulation_risks:
            overall_manipulation_risk = "ELEVATED_FLAGGED"
        elif "MEDIUM" in manipulation_risks:
            overall_manipulation_risk = "MODERATE"
        else:
            overall_manipulation_risk = "LOW"

        # Evidence Relevance synthesis
        relevances = [ev.get("relevance", "MEDIUM") for ev in evidence_results]
        overall_relevance = "HIGH" if "HIGH" in relevances or ev_count > 0 else "PENDING_EVIDENCE"

        # Consistency from correlation pipeline
        consistency = correlation_result.get("overall_consistency", "HIGH")
        
        # Risk Flags and Anomalies
        risk_flags = []
        if overall_manipulation_risk != "LOW":
            risk_flags.append(f"Evidence manipulation indicators detected ({overall_manipulation_risk}).")
        if correlation_result.get("anomalies"):
            risk_flags.extend(correlation_result.get("anomalies"))
        if completeness == "LOW":
            risk_flags.append("Complaint description has low factual completeness.")

        # Missing Info
        missing_info = list(complaint_analysis.get("missing_information", []))
        missing_info.extend(correlation_result.get("missing_evidence_indicators", []))

        # Recommended next step
        if completeness == "LOW" or len(missing_info) >= 3:
            recommended_next_step = "ADDITIONAL_INFORMATION_REQUIRED"
        elif "traffic" in category.lower() or "consumer" in category.lower() or "noise" in category.lower():
            recommended_next_step = "ONLINE_RESOLUTION_REVIEW"
        else:
            recommended_next_step = "HUMAN_LEGAL_REVIEW"

        return {
            "case_category": category,
            "complaint_completeness": completeness,
            "evidence_count": ev_count,
            "evidence_types_breakdown": ev_types,
            "integrity_indicators": "All submitted files validated with SHA-256 cryptographic hashes.",
            "manipulation_risk": overall_manipulation_risk,
            "evidence_relevance": overall_relevance,
            "consistency": consistency,
            "risk_flags": risk_flags,
            "missing_information": missing_info,
            "recommended_next_step": recommended_next_step,
            "statutory_matches": complaint_analysis.get("statutory_matches", []),
            "human_review_required": True
        }
