# hashlib, hmac and json build a signed request
import hashlib
import hmac
import json

# TestClient lets us call the app without starting a server
from fastapi.testclient import TestClient

# settings (we change them temporarily) and the app
from app.core.config import settings
from app.main import app

# the test client and the webhook URL
client = TestClient(app)
URL = "/api/v1/webhooks/whatsapp"


# helper that signs a body like Meta does
def sign(body: bytes, secret: str) -> str:
    # return the header value
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


# Meta's handshake succeeds with the right token
def test_verify_handshake(monkeypatch):
    # set a known verify token for this test
    monkeypatch.setattr(settings, "whatsapp_verify_token", "tok")
    # send the handshake request
    response = client.get(URL, params={"hub.mode": "subscribe", "hub.verify_token": "tok", "hub.challenge": "12345"})
    # the challenge must come back unchanged
    assert response.status_code == 200
    assert response.text == "12345"


# the handshake fails with a wrong token
def test_verify_wrong_token(monkeypatch):
    # set a known verify token for this test
    monkeypatch.setattr(settings, "whatsapp_verify_token", "tok")
    # send the handshake with a bad token
    response = client.get(URL, params={"hub.mode": "subscribe", "hub.verify_token": "bad", "hub.challenge": "1"})
    # must be rejected
    assert response.status_code == 403


# a post without a signature is rejected
def test_post_without_signature(monkeypatch):
    # set a known app secret
    monkeypatch.setattr(settings, "whatsapp_app_secret", "appsecret")
    # send an unsigned body
    response = client.post(URL, json={"entry": []})
    # must be rejected
    assert response.status_code == 403


# a post with a wrong signature is rejected
def test_post_with_wrong_signature(monkeypatch):
    # set a known app secret
    monkeypatch.setattr(settings, "whatsapp_app_secret", "appsecret")
    # build a body signed with the wrong secret
    body = json.dumps({"entry": []}).encode()
    headers = {"X-Hub-Signature-256": sign(body, "wrong"), "Content-Type": "application/json"}
    # send it
    response = client.post(URL, content=body, headers=headers)
    # must be rejected
    assert response.status_code == 403


# a correctly signed post with no messages is accepted
def test_post_valid_signature_no_messages(monkeypatch):
    # set a known app secret
    monkeypatch.setattr(settings, "whatsapp_app_secret", "appsecret")
    # build a body signed with the right secret
    body = json.dumps({"object": "whatsapp_business_account", "entry": []}).encode()
    headers = {"X-Hub-Signature-256": sign(body, "appsecret"), "Content-Type": "application/json"}
    # send it
    response = client.post(URL, content=body, headers=headers)
    # must be accepted
    assert response.status_code == 200