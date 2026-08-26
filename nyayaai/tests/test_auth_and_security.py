import pytest
from services.hash_service import HashService
from services.auth_service import AuthService

def test_password_hashing():
    pw = "SuperSecurePassword2026!"
    pw_hash = HashService.hash_password(pw)
    
    assert pw_hash != pw
    assert HashService.verify_password(pw, pw_hash) is True
    assert HashService.verify_password("WrongPassword", pw_hash) is False

def test_jwt_generation_and_decode():
    token = AuthService.generate_token(user_id="USER-TEST", role="citizen", full_name="Test Citizen")
    assert isinstance(token, str)
    
    payload = AuthService.decode_token(token)
    assert payload["sub"] == "USER-TEST"
    assert payload["role"] == "citizen"

def test_auth_login_endpoint(client):
    # Test Judge Login
    res = client.post('/api/auth/login', json={
        "userId": "ADMIN",
        "password": "1234",
        "role": "legal_authority"
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "token" in data

    # Test Invalid Login
    res_bad = client.post('/api/auth/login', json={
        "userId": "ADMIN",
        "password": "WrongPassword999"
    })
    assert res_bad.status_code == 401
