from fastapi import HTTPException
import pytest
from dependencies import get_current_teacher
from login_token import create_access_token

TEST_SECRET = "test-secret-key-for-pytest-only-0123"

def test_student_token_rejected_by_get_current_teacher(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET)
    monkeypatch.setenv("TOKEN_EXPIRE_MINUTES", "2")
    token = create_access_token(19, "student")

    with pytest.raises(HTTPException) as error_info:
       get_current_teacher(token)

    assert error_info.value.status_code == 401

    assert error_info.value.detail == "Invalid teacher"
