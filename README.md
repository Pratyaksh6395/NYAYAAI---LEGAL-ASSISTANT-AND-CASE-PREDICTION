# NYAYAAI---LEGAL-ASSISTANT-AND-CASE-PREDICTION
# NyayaAI — AI-Assisted Legal Assistance & Evidence Assessment Platform

NyayaAI is an AI-assisted legal assistance and evidence assessment platform that enables citizens to submit legal complaints with supporting images, videos, audio recordings, and documents. Each evidence type is processed through a dedicated analysis pipeline for integrity indicators, metadata, content, relevance, and potential anomalies. A separate complaint-analysis pipeline extracts structured information from the complaint, while an independent correlation pipeline compares the complaint with all available evidence to identify consistency, missing information, and potential discrepancies. An assessment pipeline then generates a preliminary case assessment and a routing pipeline recommends an appropriate next-step workflow. The platform follows a human-in-the-loop architecture, ensuring that AI provides analytical assistance while final legal and judicial decisions remain with authorized human authorities.

---

## 🏛️ Key Principles & Architecture

1. **Human-in-the-Loop Model**: AI performs evidence integrity analysis, manipulation risk checks, and multi-modal correlation. Final judicial orders and hearing management are exclusively handled by authorized Magistrates.
2. **Dedicated Independent Pipelines**:
   - 🖼️ **Image Pipeline** (`pipelines/image/`): MIME validation, SHA-256 integrity hash, EXIF/GPS/Device extraction, Error Level Analysis (ELA) & manipulation detection, visual relevance.
   - 🎥 **Video Pipeline** (`pipelines/video/`): Container validation, metadata extraction, intelligent keyframe sampling, timeline generation, and direct delegation of extracted audio to the Audio Pipeline.
   - 🎙️ **Audio Pipeline** (`pipelines/audio/`): Format validation, waveform/bitrate extraction, speech-to-text transcript generation with timestamped segments, cut/splice anomaly detection.
   - 📄 **Document Pipeline** (`pipelines/document/`): PDF/DOCX/TXT native parsing with OCR fallback, legal entity extraction (Names, Dates, Locations, FIR numbers, BNS/IPC sections, monetary claims).
   - 📝 **Complaint Pipeline** (`pipelines/complaint/`): Factual narrative extraction, party identification, statutory mapping, completeness scoring.
   - 🔗 **Correlation Pipeline** (`pipelines/correlation/`): Temporal consistency, location matching, party cross-verification, and identification of uncorroborated claims.
   - 📊 **Assessment Pipeline** (`pipelines/assessment/`): Synthesizes all multi-modal outputs into an explainable **Preliminary Case Assessment**.
   - 🧭 **Routing Pipeline** (`pipelines/routing/`): Recommends procedural pathways (`ONLINE_RESOLUTION_REVIEW`, `OFFLINE_PROCEEDING_REVIEW`, `ADDITIONAL_INFORMATION_REQUIRED`, `HUMAN_REVIEW_REQUIRED`).
3. **Cryptographic Integrity**: SHA-256 hashing on all uploaded evidence files. Original files are preserved untouched.
4. **Preserved UI**: 100% preservation of the deliberate government/judicial aesthetic (`#003366`, `#ff9933`, `#27ae60`, `#c0392b`).

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- (Optional) MongoDB Atlas connection string (in `.env`). If offline, a built-in transparent datastore ensures zero downtime.

### 2. Installation
```bash
# Navigate to project directory
cd nyayaai

# Install dependencies
python -m pip install -r requirements.txt
```

### 3. Running the Server
```bash
python app.py
```
The server will start on: **`http://localhost:5000`**

---

## 🌐 Portals & User Roles

| Portal | URL | Credentials / Access |
|---|---|---|
| **Public Citizen Portal** | `http://localhost:5000/index.html` | Citizen registration, Case filing, Live tracking, AI Legal Help |
| **Judiciary Dashboard** | `http://localhost:5000/judiciary.html` | Judge review, AI Pipeline Audits, Verdicts, Hearing Scheduling |
| **Unified Portal Login** | `http://localhost:5000/login.html` | Citizen (`1234` / `1234`) or Judge (`ADMIN` / `1234`) |

---

## 🧪 Running Automated Tests

Run the complete pytest test suite:
```bash
python -m pytest tests/ -v
```

---

## 🔒 Security & Explainability

- **Zero Plaintext Passwords**: Uses `bcrypt` password hashing with salts.
- **JWT Authorization**: Role-based access control (`citizen`, `legal_authority`).
- **Path Traversal Protection**: Secure filename sanitization and isolation by Case ID.
- **Audit Logs**: All sensitive operations (logins, evidence uploads, downloads, hearing notices) recorded with actor, action, and timestamps.
