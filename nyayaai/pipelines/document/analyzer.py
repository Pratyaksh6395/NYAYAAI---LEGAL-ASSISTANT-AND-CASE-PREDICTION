import re

class DocumentEntityAnalyzer:
    @staticmethod
    def analyze(text: str, complaint_data: dict = None) -> dict:
        """
        Extracts structured legal entities: dates, locations, case/FIR numbers,
        monetary claims, statutory references, and checks consistency with complaint.
        """
        if not text:
            text = ""

        # 1. Extract Dates
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
            r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b'
        ]
        dates = []
        for pat in date_patterns:
            matches = re.findall(pat, text, flags=re.IGNORECASE)
            dates.extend(matches)
        dates = list(set(dates))

        # 2. Extract Statutory References (e.g. IPC, BNS, Section, Act)
        statutory_patterns = [
            r'\b(?:Section|Sec\.?|धारा)\s+\d+[A-Za-z]?(?:\s+(?:IPC|CrPC|BNS|BNSS|NI Act|Motor Vehicles Act|IT Act))?\b',
            r'\b(?:BNS|IPC|CrPC)\s+Section\s+\d+\b',
            r'\bSection\s+138\b'
        ]
        sections = []
        for pat in statutory_patterns:
            matches = re.findall(pat, text, flags=re.IGNORECASE)
            sections.extend(matches)
        sections = list(set(sections))

        # 3. Extract Monetary Claims / Currency
        money_pattern = r'(?:Rs\.?|INR|₹|\$)\s*[\d,]+(?:\.\d{2})?'
        amounts = re.findall(money_pattern, text)

        # 4. Extract Case / Reference Numbers
        case_no_pattern = r'\b(?:FIR|Case|Challan|CR|Suit|Writ)\s*(?:No\.?|Number)?\s*[:#-]?\s*[\w\d/-]+\b'
        case_numbers = re.findall(case_no_pattern, text, flags=re.IGNORECASE)

        # 5. Extract Locations
        locations = []
        common_cities = ['Meerut', 'Delhi', 'Noida', 'Ghaziabad', 'Lucknow', 'Uttar Pradesh', 'Mumbai']
        for city in common_cities:
            if re.search(r'\b' + re.escape(city) + r'\b', text, flags=re.IGNORECASE):
                locations.append(city)

        # 6. Extract Parties / Names
        entities = []
        name_patterns = [
            r'\b(?:Mr\.|Mrs\.|Ms\.|Shri|Smt\.|Advocate|Judge|Petitioner|Respondent|Applicant)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        ]
        for pat in name_patterns:
            matches = re.findall(pat, text)
            entities.extend(matches)
        entities = list(set(entities))

        # Compare with complaint claims
        inconsistencies = []
        if complaint_data:
            complaint_loc = complaint_data.get("location", "")
            if complaint_loc and locations:
                # Check if location mentioned in document differs completely
                loc_found = any(loc.lower() in complaint_loc.lower() or complaint_loc.lower() in loc.lower() for loc in locations)
                if not loc_found:
                    inconsistencies.append(f"Document mentions location '{', '.join(locations)}' which differs from complaint location '{complaint_loc}'.")

        return {
            "entities": entities[:10],
            "dates": dates[:10],
            "locations": locations,
            "statutory_references": sections,
            "monetary_amounts": amounts[:5],
            "case_references": case_numbers[:5],
            "inconsistencies": inconsistencies,
            "relevance": "HIGH" if (dates or sections or amounts or case_numbers) else "MEDIUM"
        }
