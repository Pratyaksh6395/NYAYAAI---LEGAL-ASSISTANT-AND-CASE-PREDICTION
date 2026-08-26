class RoutingRules:
    @staticmethod
    def determine_route(assessment_dict: dict) -> dict:
        """
        Determines the procedural legal pathway:
        - ONLINE_RESOLUTION_REVIEW: High-completeness small claims, traffic e-challan, consumer grievance.
        - OFFLINE_PROCEEDING_REVIEW: Severe claims, property boundary physical inspection, cyber forensic hearing.
        - ADDITIONAL_INFORMATION_REQUIRED: Incomplete statements or missing essential records.
        - HUMAN_REVIEW_REQUIRED: Always present as primary gateway.
        """
        assessment = assessment_dict.get("assessment", {})
        category = assessment.get("case_category", "").lower()
        completeness = assessment.get("complaint_completeness", "MODERATE")
        missing = assessment.get("missing_information", [])
        risk_flags = assessment.get("risk_flags", [])

        if completeness == "LOW" or len(missing) >= 3:
            recommendation = "ADDITIONAL_INFORMATION_REQUIRED"
            reason = "Essential factual details or primary supporting evidence missing from case filing."
            action_code = "NOTICE_FOR_SUPPLEMENTARY_INFO"
        elif "property" in category or "cyber" in category or len(risk_flags) > 1:
            recommendation = "OFFLINE_PROCEEDING_REVIEW"
            reason = "Complex subject matter or forensic evidence requiring physical courtroom scrutiny / testimony."
            action_code = "SCHEDULE_DISTRICT_COURT_HEARING"
        elif "traffic" in category or "consumer" in category or "noise" in category:
            recommendation = "ONLINE_RESOLUTION_REVIEW"
            reason = "Suitable for high-speed digital dispute resolution, virtual hearing, or fast-track verdict proposal."
            action_code = "FAST_TRACK_VERDICT_PROPOSAL"
        else:
            recommendation = "HUMAN_REVIEW_REQUIRED"
            reason = "General judicial review by designated judicial officer."
            action_code = "ASSIGN_MAGISTRATE"

        return {
            "recommended_route": recommendation,
            "procedural_action_code": action_code,
            "justification": reason,
            "estimated_resolution_tier": "Tier 1 (Fast-Track Digital)" if recommendation == "ONLINE_RESOLUTION_REVIEW" else "Tier 2 (Formal Proceeding)",
            "human_in_the_loop_mandatory": True,
            "disclaimer": "Procedural routing recommendation only. Final hearing and scheduling decided by authorized Magistrate."
        }
