import re
from flask import Blueprint, request, jsonify

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/api/ai/ask-legal-help', methods=['POST'])
def ask_legal_help():
    """
    NyayaAI Legal Help Advisor for Citizens.
    Provides guidance on Indian statutory law (BNS 2023, IPC, Consumer Act, MV Act, IT Act),
    evidence requirements, and procedural steps.
    """
    data = request.get_json() or {}
    query = data.get('query', '').strip()

    if not query:
        return jsonify({"success": False, "message": "Query string is required."}), 400

    q_lower = query.lower()

    # Rule-based and structured legal advisory engine
    if "traffic" in q_lower or "challan" in q_lower or "red light" in q_lower or "helmet" in q_lower:
        reply = (
            "🚦 **Traffic Violation & E-Challan Dispute Guidance / ट्रैफिक चालान विवाद**:\n\n"
            "• **Applicable Law**: Motor Vehicles (Amendment) Act, 2019 / Section 177 & 184.\n"
            "• **Evidence Needed**: Upload timestamped dashcam / photograph of vehicle, receipt of valid RC/Insurance/PUC, or GPS location records.\n"
            "• **Next Procedural Step**: File a grievance via NyayaAI portal or Virtual Court for fast-track summary resolution."
        )
    elif "noise" in q_lower or "loudspeaker" in q_lower or "sound" in q_lower or "dastur" in q_lower:
        reply = (
            "🔊 **Noise Pollution & Public Nuisance / ध्वनि प्रदूषण व उपद्रव**:\n\n"
            "• **Applicable Law**: Bharatiya Nyaya Sanhita (BNS) Section 270 (Public Nuisance) & Noise Pollution (Regulation & Control) Rules 2000.\n"
            "• **Evidence Needed**: Timestamped audio/video recording showing decibel level disruption after 10:00 PM, location proof.\n"
            "• **Next Procedural Step**: Submit complaint with audio evidence for immediate municipal/police notice."
        )
    elif "cyber" in q_lower or "fraud" in q_lower or "scam" in q_lower or "bank" in q_lower or "otp" in q_lower:
        reply = (
            "💻 **Cyber Crime & Online Financial Fraud / साइबर अपराध व धोखाधड़ी**:\n\n"
            "• **Applicable Law**: Information Technology Act 2000 (Sec 66D) & BNS 2023 (Sec 318 - Cheating).\n"
            "• **Evidence Needed**: Bank transaction statement (PDF), screenshot of fraudulent SMS/WhatsApp messages with visible phone numbers/URLs.\n"
            "• **Next Procedural Step**: File immediately here and report to national helpline 1930."
        )
    elif "consumer" in q_lower or "refund" in q_lower or "defective" in q_lower or "flipkart" in q_lower or "amazon" in q_lower:
        reply = (
            "🛒 **Consumer Grievance & Defective Products / उपभोक्ता शिकायत**:\n\n"
            "• **Applicable Law**: Consumer Protection Act, 2019 / Section 35.\n"
            "• **Evidence Needed**: Purchase invoice/tax bill (PDF/Image), warranty card, unboxing video or photographs of defective item.\n"
            "• **Next Procedural Step**: Notice to vendor; eligible for Online Dispute Resolution (ODR)."
        )
    elif "property" in q_lower or "rent" in q_lower or "tenant" in q_lower or "land" in q_lower:
        reply = (
            "🏠 **Property & Tenancy Dispute / संपत्ति व किरायेदारी विवाद**:\n\n"
            "• **Applicable Law**: Transfer of Property Act, 1882 & BNS Section 329 (Criminal Trespass).\n"
            "• **Evidence Needed**: Registered rent agreement, property deed/khatauni, electricity bills, photos of disputed boundary.\n"
            "• **Next Procedural Step**: Submit case for preliminary evidence correlation and District Court review."
        )
    else:
        reply = (
            f"⚖️ **NyayaAI Legal Guidance / कानूनी मार्गदर्शन**:\n\n"
            f"Regarding your query on *'{query}'*:\n"
            "• **Legal Assessment**: You can register this matter under the relevant category in NyayaAI.\n"
            "• **Evidence Recommendation**: Please attach original photographs, videos, audio recordings, or PDF document records.\n"
            "• **Disclaimer**: NyayaAI provides analytical guidance under human-in-the-loop judicial supervision. Final legal determinations are made by authorized judicial magistrates."
        )

    return jsonify({
        "success": True,
        "query": query,
        "response": reply,
        "disclaimer": "AI preliminary guidance for informational assistance. Consult authorized legal counsel for formal representation."
    }), 200
