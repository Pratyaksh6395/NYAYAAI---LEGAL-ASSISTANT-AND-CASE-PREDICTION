import io
import pytest

def test_full_nyayaai_end_to_end_flow(client, sample_image, sample_document):
    # 1. Citizen Login
    login_res = client.post('/api/auth/login', json={
        "userId": "1234",
        "password": "1234",
        "role": "citizen"
    })
    assert login_res.status_code == 200
    token = login_res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Register New Complaint
    case_payload = {
        "fullName": "Pratyaksh Mittal",
        "mobile": "9999988888",
        "idType": "Aadhaar Card",
        "category": "Property Matter",
        "description": "Boundary wall encroachment dispute on 10 August 2026 at Meerut. Relevant deed and site photo submitted.",
        "location": "Meerut, Uttar Pradesh"
    }
    reg_res = client.post('/api/cases/register', json=case_payload, headers=headers)
    assert reg_res.status_code == 201
    case_data = reg_res.get_json()
    case_id = case_data["caseId"]
    assert case_id.startswith("NYA-MRT-")

    # 3. Upload Evidence Files (Image and Document)
    with open(sample_image, 'rb') as img_f, open(sample_document, 'rb') as doc_f:
        data = {
            'files': [
                (io.BytesIO(img_f.read()), 'site_photo.jpg'),
                (io.BytesIO(doc_f.read()), 'agreement.txt')
            ]
        }
        ev_res = client.post(f'/api/complaints/{case_id}/evidence', data=data, content_type='multipart/form-data', headers=headers)
        assert ev_res.status_code == 201
        ev_json = ev_res.get_json()
        assert ev_json["success"] is True
        assert len(ev_json["evidence"]) == 2

    # 4. Trigger & Inspect Multi-Pipeline Assessment
    assess_res = client.post(f'/api/complaints/{case_id}/assessment')
    assert assess_res.status_code == 200
    assess_data = assess_res.get_json()["assessmentData"]
    assert assess_data["caseId"] == case_id
    assert assess_data["evidenceCount"] == 2
    assert assess_data["preliminaryAssessment"]["human_review_required"] is True

    # 5. Citizen Live Tracking
    track_res = client.get(f'/api/cases/{case_id}/track')
    assert track_res.status_code == 200
    track_data = track_res.get_json()
    assert track_data["case"]["caseId"] == case_id
    assert len(track_data["timeline"]) == 4

    # 6. Judge Hearing Scheduling
    hearing_res = client.post('/api/hearings', json={
        "caseId": case_id,
        "hearingDate": "2026-09-01 11:30",
        "mode": "Virtual Video Conference (District Court Meerut)",
        "judgeNotes": "Petitioner and Respondent to attend online."
    })
    assert hearing_res.status_code == 201

    # 7. Judge Verdict Update
    status_res = client.put('/api/cases/update-status', json={
        "caseId": case_id,
        "status": "Approved & Verdict Passed"
    })
    assert status_res.status_code == 200

    # 8. Interactive AI Legal Help Query
    ai_res = client.post('/api/ai/ask-legal-help', json={
        "query": "What are the rules for traffic dispute challan in Meerut?"
    })
    assert ai_res.status_code == 200
    assert "Motor Vehicles" in ai_res.get_json()["response"]
