import os
from datetime import datetime, timezone, timedelta
import jwt
import pytest
from login_token import create_access_token


TEST_SECRET = "test-secret-key-for-pytest-only-0123"

def test_token_is_string(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    assert isinstance(create_access_token(60, "teacher"), str)

def test_decode_gives_original_sub(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    token = create_access_token(90, "teacher")
    payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=["HS256"])
    assert payload["sub"]  == "90"

def test_sub_is_string(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    token = create_access_token(90, "teacher")
    payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=["HS256"])
    assert isinstance(payload["sub"], str)

def test_exp_is_in_the_future(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")

    token = create_access_token(90, "teacher")
    payload = jwt.decode(token, TEST_SECRET, algorithms=["HS256"])

    now = datetime.now(timezone.utc).timestamp()
    assert payload["exp"] > now

def test_payload_contains_only_sub_iat_exp_role(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")

    token = create_access_token(90, "teacher")
    payload = jwt.decode(token, TEST_SECRET, algorithms=["HS256"])

    assert set(payload.keys()) == {"sub", "iat", "exp", "role"}

def test_exp_is_expire_minutes_after_iat(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")

    token = create_access_token(90, "teacher")
    payload = jwt.decode(token, TEST_SECRET, algorithms=["HS256"])

    assert payload["exp"] - payload["iat"] == 2 * 60

def test_wrong_secret_is_rejected(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")

    token = create_access_token(90, "teacher")

    with pytest.raises(jwt.InvalidSignatureError):
         jwt.decode(token, "a-completely-different-test-secret-456", algorithms=["HS256"])


def test_expired_token_rejected(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "-1")

    token = create_access_token(90, "teacher")

    with pytest.raises(jwt.ExpiredSignatureError):
         jwt.decode(token, TEST_SECRET, algorithms=["HS256"])

def test_tampered_token_is_rejected(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")

    token = create_access_token(90, "teacher")

    # A JWT is three parts joined by dots: header.payload.signature
    header, payload, signature = token.split(".")

    # Change the first character of the payload to something different
    new_first = "A" if payload[0] != "A" else "B"
    tampered_payload = new_first + payload[1:]

    # Put the three parts back together, keeping the ORIGINAL signature
    tampered_token = ".".join([header, tampered_payload, signature])

    with pytest.raises(jwt.InvalidTokenError):
        jwt.decode(tampered_token, TEST_SECRET, algorithms=["HS256"])

