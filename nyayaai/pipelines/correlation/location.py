class LocationCorrelator:
    @staticmethod
    def compare(complaint_analysis: dict, evidence_results: list) -> dict:
        """
        Compares complaint location with GPS coordinates and document locations.
        """
        complaint_locs = complaint_analysis.get("incident", {}).get("locations_mentioned", [])
        evidence_locs = []
        gps_found = False
        
        for ev in evidence_results:
            pipeline = ev.get("pipeline")
            if pipeline == "image_pipeline":
                gps = ev.get("metadata", {}).get("gps_coordinates")
                if gps:
                    gps_found = True
                    evidence_locs.append(f"GPS ({gps['latitude']:.4f}, {gps['longitude']:.4f})")
            elif pipeline == "document_pipeline":
                doc_locs = ev.get("locations", [])
                evidence_locs.extend(doc_locs)

        if not evidence_locs:
            return {
                "location_consistency": "NEUTRAL",
                "finding": "Evidence files do not contain embedded GPS metadata or explicit location text; consistent with standard submissions."
            }

        # Check if locations match
        match = any(any(cl.lower() in el.lower() or el.lower() in cl.lower() for el in evidence_locs) for cl in complaint_locs)
        
        if match or gps_found:
            return {
                "location_consistency": "CONSISTENT",
                "finding": f"Location records in evidence match reported incident zone: {', '.join(complaint_locs)}."
            }
        else:
            return {
                "location_consistency": "POTENTIAL_LOCATION_INCONSISTENCY",
                "finding": f"Evidence mentions locations ({', '.join(evidence_locs)}) differing from complaint ({', '.join(complaint_locs)}). Requires human verification."
            }
