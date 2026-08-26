import re

class ComplaintExtractor:
    @staticmethod
    def extract_structured_elements(complaint_dict: dict) -> dict:
        """
        Parses complaint text and fields to extract structured facts:
        - Dates and Times
        - Locations
        - Parties
        - Alleged Harm
        - Mentioned Evidence (e.g. photos, cctv, receipts)
        - Legal / Statutory Matches
        """
        desc = complaint_dict.get("description", "")
        category = complaint_dict.get("category", "General Complaint")
        full_name = complaint_dict.get("fullName", "")
        location_field = complaint_dict.get("location", "Meerut, Uttar Pradesh")
        
        # 1. Dates and Times in text
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b(?:yesterday|today|last night|last week|on \d{1,2}(?:th|st|nd|rd)? (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)\b',
            r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b'
        ]
        dates = []
        for pat in date_patterns:
            matches = re.findall(pat, desc, flags=re.IGNORECASE)
            dates.extend(matches)

        time_patterns = [
            r'\b\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM|hrs|hours)\b',
            r'\b(?:morning|afternoon|evening|night|around \d{1,2} o\'clock)\b'
        ]
        times = []
        for pat in time_patterns:
            matches = re.findall(pat, desc, flags=re.IGNORECASE)
            times.extend(matches)

        # 2. Locations
        locations = [location_field]
        known_places = ['Meerut', 'Begum Bridge', 'Shastri Nagar', 'Modipuram', 'Partapur', 'Delhi Road', 'Mall Road']
        for p in known_places:
            if re.search(r'\b' + re.escape(p) + r'\b', desc, flags=re.IGNORECASE):
                if p not in locations:
                    locations.append(p)

        # 3. Mentioned Evidence types in narrative
        mentioned_evd = []
        if re.search(r'\b(?:photo|picture|image|tasveer|camera)\b', desc, flags=re.IGNORECASE):
            mentioned_evd.append("Photographic / Image Evidence")
        if re.search(r'\b(?:video|cctv|recording|footage)\b', desc, flags=re.IGNORECASE):
            mentioned_evd.append("Video / CCTV Footage")
        if re.search(r'\b(?:audio|call recording|voice|audio clip)\b', desc, flags=re.IGNORECASE):
            mentioned_evd.append("Audio Recording")
        if re.search(r'\b(?:bill|receipt|document|challan|agreement|contract|paper|affidavit)\b', desc, flags=re.IGNORECASE):
            mentioned_evd.append("Documentary Records / Receipts")

        # 4. Statutory Classification Rules (BNS / IPC / MV Act / IT Act)
        statutory_matches = []
        lower_desc = desc.lower()
        if "traffic" in category.lower() or "challan" in lower_desc or "signal" in lower_desc or "vehicle" in lower_desc:
            statutory_matches.append({
                "act": "Motor Vehicles Act, 1988",
                "section": "Section 177 / 184 (Traffic Regulation & Dispute Procedure)",
                "relevance": "Direct violation / challan dispute assessment"
            })
        if "noise" in category.lower() or "loudspeaker" in lower_desc or "nuisance" in lower_desc:
            statutory_matches.append({
                "act": "Bharatiya Nyaya Sanhita (BNS) 2023 / Noise Pollution Rules",
                "section": "BNS Section 270 (Public Nuisance)",
                "relevance": "Unreasonable noise disturbance in residential zone"
            })
        if "consumer" in category.lower() or "refund" in lower_desc or "defective" in lower_desc or "warranty" in lower_desc:
            statutory_matches.append({
                "act": "Consumer Protection Act, 2019",
                "section": "Section 35 (Grievance for Deficient Service or Goods)",
                "relevance": "Consumer rights and compensation claim"
            })
        if "cyber" in category.lower() or "fraud" in lower_desc or "online" in lower_desc or "scam" in lower_desc or "hacked" in lower_desc:
            statutory_matches.append({
                "act": "Information Technology Act, 2000 & BNS 2023",
                "section": "IT Act Section 66D / BNS Section 318 (Cheating by Personation & Cyber Fraud)",
                "relevance": "Electronic transaction manipulation or identity fraud"
            })
        if "property" in category.lower() or "tenant" in lower_desc or "landlord" in lower_desc or "encroach" in lower_desc:
            statutory_matches.append({
                "act": "Transfer of Property Act & BNS 2023",
                "section": "BNS Section 329 (Criminal Trespass / Encroachment)",
                "relevance": "Property possession and boundary dispute"
            })

        return {
            "dates": list(set(dates)),
            "times": list(set(times)),
            "locations": locations,
            "mentioned_evidence": mentioned_evd,
            "statutory_matches": statutory_matches
        }
