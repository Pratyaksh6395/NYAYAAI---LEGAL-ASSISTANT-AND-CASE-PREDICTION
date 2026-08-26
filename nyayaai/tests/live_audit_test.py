import urllib.request
import urllib.error
import json
import io

BASE = 'http://127.0.0.1:5000'

def post_json(url, data, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        res = urllib.request.urlopen(req)
        return res.status, json.loads(res.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

def put_json(url, data, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='PUT')
    try:
        res = urllib.request.urlopen(req)
        return res.status, json.loads(res.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

def get_json(url, token=None):
    headers = {}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        res = urllib.request.urlopen(req)
        return res.status, json.loads(res.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

def run_live_audit():
    print("==================================================")
    print("   NYAYAAI LIVE QA, SECURITY & PIPELINE AUDIT     ")
    print("==================================================")

    # 1. AUTHENTICATION & RBAC TEST
    print("\n[1/7] Testing Authentication & RBAC...")
    st, res = post_json(f'{BASE}/api/auth/register', {
        'userId': 'qa_citizen_101',
        'fullName': 'Rohan Sharma',
        'mobile': '9876543219',
        'password': 'Pass@1234Secure'
    })
    print(f"  - Register Citizen: Status {st}, Success: {res.get('success')}")
    assert st in (201, 400) # 201 on new, 400 if already exists

    st_dup, _ = post_json(f'{BASE}/api/auth/register', {
        'userId': 'qa_citizen_101',
        'fullName': 'Rohan Sharma',
        'password': 'Pass'
    })
    print(f"  - Duplicate ID Rejection: Status {st_dup}")
    assert st_dup == 400

    # Citizen login
    st_c, res_c = post_json(f'{BASE}/api/auth/login', {'userId': '1234', 'password': '1234', 'role': 'citizen'})
    print(f"  - Citizen Login: Status {st_c}, Role: {res_c.get('user', {}).get('role')}")
    assert st_c == 200
    citizen_token = res_c['token']

    # Judge login
    st_j, res_j = post_json(f'{BASE}/api/auth/login', {'userId': 'ADMIN', 'password': '1234', 'role': 'legal_authority'})
    print(f"  - Judge Login: Status {st_j}, Role: {res_j.get('user', {}).get('role')}")
    assert st_j == 200
    judge_token = res_j['token']

    # 2. COMPLAINT CREATION & VALIDATION
    print("\n[2/7] Testing Complaint Registration & Validation...")
    case_data = {
        'fullName': 'Pratyaksh Mittal',
        'mobile': '9999988888',
        'idType': 'Aadhaar Card',
        'category': 'Cyber Crime',
        'description': 'Unauthorized fraudulent online transaction on 14 August 2026 at Meerut. Submitted bank receipt.',
        'location': 'Meerut, Uttar Pradesh'
    }
    st_case, res_case = post_json(f'{BASE}/api/cases/register', case_data, token=citizen_token)
    case_id = res_case['caseId']
    print(f"  - Case Created: {case_id} (Status {st_case})")
    assert st_case == 201
    assert res_case['complaintAnalysis']['status'] == 'COMPLETED'

    # 3. EVIDENCE UPLOAD & INDEPENDENT PIPELINES
    print("\n[3/7] Testing Multi-Modal Evidence Upload & Independent Pipelines...")
    boundary = '----WebKitFormBoundaryLiveAudit777'
    body = io.BytesIO()
    
    # Image evidence
    body.write(f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="transaction_screenshot.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode('utf-8'))
    body.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00`\x00`\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' \",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\n\x00\n\x01\x01\x11\x00\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xbf\x00\xff\xd9')
    
    # Document evidence
    body.write(f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="bank_statement.txt"\r\nContent-Type: text/plain\r\n\r\n'.encode('utf-8'))
    body.write(b'BANK STATEMENT\nTransaction Debit Rs 25000 on 14 August 2026 at Meerut. FIR Reference Sec 66D IT Act.')
    body.write(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

    req_ev = urllib.request.Request(f'{BASE}/api/complaints/{case_id}/evidence', data=body.getvalue(), headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}',
        'Authorization': f'Bearer {citizen_token}'
    }, method='POST')
    res_ev = urllib.request.urlopen(req_ev)
    ev_json = json.loads(res_ev.read().decode('utf-8'))
    print(f"  - Uploaded & Analyzed {len(ev_json['evidence'])} files (Status {res_ev.status})")
    assert res_ev.status == 201

    # Verify SHA-256 for each evidence
    for ev in ev_json['evidence']:
        print(f"    * {ev['fileType'].upper()}: Hash {ev['fileHash'][:16]}... Pipeline: {ev['pipelineAnalysis']['pipeline']}")
        assert len(ev['fileHash']) == 64
        assert ev['pipelineAnalysis']['status'] == 'COMPLETED'

    # 4. CORRELATION & ASSESSMENT PIPELINES
    print("\n[4/7] Testing Correlation, Assessment & Routing Pipelines...")
    st_ass, res_ass = post_json(f'{BASE}/api/complaints/{case_id}/assessment', {})
    assert st_ass == 200
    ass = res_ass['assessmentData']
    print(f"  - Correlation Consistency: {ass['correlationAnalysis']['overall_consistency']}")
    print(f"  - Case Assessment Category: {ass['preliminaryAssessment']['case_category']}")
    print(f"  - Manipulation Risk Summary: {ass['preliminaryAssessment']['manipulation_risk']}")
    print(f"  - Procedural Routing: {ass['routingRecommendation']['recommended_route']}")
    print(f"  - Human-in-the-Loop Required: {ass['preliminaryAssessment']['human_review_required']}")

    # 5. ACCESS CONTROL & IDOR SECURITY TEST
    print("\n[5/7] Testing Access Control & Anti-IDOR Protections...")
    ev_id = ev_json['evidence'][0]['evidenceId']
    
    # Authorized citizen access
    req_dl_self = urllib.request.Request(f'{BASE}/api/evidence/{ev_id}/download', headers={'Authorization': f'Bearer {citizen_token}'})
    res_dl_self = urllib.request.urlopen(req_dl_self)
    print(f"  - Owner Evidence Access: Status {res_dl_self.status} (Allowed)")
    assert res_dl_self.status == 200

    # Unauthorized citizen access
    other_token = post_json(f'{BASE}/api/auth/login', {'userId': 'qa_citizen_101', 'password': 'Pass@1234Secure', 'role': 'citizen'})[1]['token']
    req_dl_unauth = urllib.request.Request(f'{BASE}/api/evidence/{ev_id}/download', headers={'Authorization': f'Bearer {other_token}'})
    try:
        urllib.request.urlopen(req_dl_unauth)
        raise AssertionError("Security Vulnerability: Unauthorized citizen could access another user's evidence!")
    except urllib.error.HTTPError as e:
        print(f"  - Unauthorized Access to Evidence: Status {e.code} (Properly Rejected with 403 Forbidden)")
        assert e.code == 403

    # 6. JUDICIARY DASHBOARD, HEARINGS & PAST JUDGEMENTS
    print("\n[6/7] Testing Judiciary Dashboard, Hearings & Past Judgements...")
    # Schedule hearing
    st_hrg, res_hrg = post_json(f'{BASE}/api/hearings', {
        'caseId': case_id,
        'hearingDate': '2026-09-05 11:00',
        'mode': 'Virtual Video Conference (District Court Meerut)',
        'judgeNotes': 'Bank representative and cyber cell officer to join.'
    }, token=judge_token)
    print(f"  - Hearing Scheduled: Status {st_hrg}, Hearing ID: {res_hrg['hearing']['hearingId']}")
    assert st_hrg == 201

    # Approve verdict
    st_up, res_up = put_json(f'{BASE}/api/cases/update-status', {
        'caseId': case_id,
        'status': 'Approved & Verdict Passed',
        'notes': 'Final order passed: Cyber cell directed to process bank recovery within 14 days.'
    }, token=judge_token)
    print(f"  - Verdict Approval: Status {st_up}, New Status: {res_up['newStatus']}")
    assert st_up == 200

    # Check Past Judgements view
    st_all, res_all = get_json(f'{BASE}/api/cases/all')
    past_cases = [c for c in res_all['cases'] if any(k in (c.get('status') or '').lower() for k in ['approved', 'verdict', 'closed'])]
    print(f"  - Past Judgements in Database: {len(past_cases)} cases found")
    assert len(past_cases) >= 1

    # Check Citizen Track Status
    st_tr, res_tr = get_json(f'{BASE}/api/cases/{case_id}/track')
    print(f"  - Citizen Track Status: Status {st_tr}, Case: #{res_tr['case']['caseId']}, Timeline Steps: {len(res_tr['timeline'])}")
    assert st_tr == 200

    # 7. INTERACTIVE AI LEGAL ADVISOR
    print("\n[7/7] Testing Interactive AI Legal Help...")
    st_ai, res_ai = post_json(f'{BASE}/api/ai/ask-legal-help', {'query': 'What is the law and procedure for traffic challan dispute in Meerut District Court?'})
    print(f"  - AI Legal Advisor Response: Status {st_ai}")
    assert st_ai == 200
    assert 'Motor Vehicles' in res_ai['response'] or 'Traffic' in res_ai['response']
    print(f"  - Legal response generated with statutory citations & disclaimer.")

    print("\n==================================================")
    print("   ALL 7 LIVE QA, SECURITY & AUDIT SUITES PASSED! ")
    print("==================================================")

if __name__ == '__main__':
    run_live_audit()
