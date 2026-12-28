import pytest
from auth import hash_password, verify_password


def test_verify_password():
    hashed = hash_password("Gunjan-Redu")
    assert verify_password(hashed, "Gunjan-Redu")

def test_verify_wrong_password():
    hashed = hash_password("Gunjan-Redu")
    assert verify_password(hashed, "Gunjan") == False

def test_password_is_case_sensitive():
    hashed = hash_password("Gunjan-Redu")
    assert verify_password(hashed, "gunjan-redu") == False

def test_same_password_gives_different_hashes():
    assert hash_password("Gunjan-Redu") != hash_password("Gunjan-Redu")

def test_hash_is_string():
    assert isinstance(hash_password("Gunjan-Redu"), str)

def test_hash_is_bcrypt_format():
    assert  hash_password("Gunjan-Redu")[0:4] ==  "$2b$"

def test_hash_password_not_equal_plain_password():
    assert hash_password("Gunjan-Redu") != "Gunjan-Redu"

def test_broken_hash_returns_false_not_crash():
    assert verify_password("fakehash", "fakehash") == False