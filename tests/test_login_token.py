import os
import jwt
import pytest
from login_token import create_access_token


def test_token_is_string(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    assert isinstance(create_access_token(60), str)

def test_decode_gives_original_sub(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    token = create_access_token(90)
    payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=["HS256"])
    assert payload["sub"]  == "90"

def test_sub_is_string(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-0123")
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    token = create_access_token(90)
    payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=["HS256"])
    assert isinstance(payload["sub"], str)








