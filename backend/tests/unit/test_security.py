# import the helpers we want to test
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


# a correct password should verify
def test_password_hash_and_verify():
    # hash a password
    hashed = hash_password("my-secret-pass")
    # the hash must not equal the plain password
    assert hashed != "my-secret-pass"
    # the right password verifies
    assert verify_password("my-secret-pass", hashed)
    # a wrong password fails
    assert not verify_password("wrong-pass", hashed)


# a token should return the same user id
def test_token_round_trip():
    # create a token for a fake id
    token = create_access_token("user-123")
    # decoding gives back the same id
    assert decode_access_token(token) == "user-123"


# a tampered token must be rejected
def test_bad_token_rejected():
    # garbage text is not a valid token
    assert decode_access_token("not-a-real-token") is None