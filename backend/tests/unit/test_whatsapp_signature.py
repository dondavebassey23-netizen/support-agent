# hashlib and hmac build a real signature for the test
import hashlib
import hmac

# the function we want to test
from app.services.whatsapp_service import verify_signature


# helper that signs a body like Meta does
def sign(body: bytes, secret: str) -> str:
    # return the header value
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


# a correct signature is accepted
def test_valid_signature():
    # sign and verify the same body
    assert verify_signature(b'{"a":1}', sign(b'{"a":1}', "secret"), "secret")


# a signature made with another secret is rejected
def test_wrong_secret():
    # signed with a different secret
    assert not verify_signature(b'{"a":1}', sign(b'{"a":1}', "other"), "secret")


# a changed body, a missing header or an empty secret are all rejected
def test_tampered_missing_and_unconfigured():
    # the body changed after signing
    assert not verify_signature(b'{"a":2}', sign(b'{"a":1}', "secret"), "secret")
    # no header at all
    assert not verify_signature(b'{"a":1}', None, "secret")
    # server has no secret configured (must fail closed)
    assert not verify_signature(b'{"a":1}', sign(b'{"a":1}', ""), "")