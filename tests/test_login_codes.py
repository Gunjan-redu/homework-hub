import pytest

from login_codes import generate_login_code


def test_generate_login_code():
    code = generate_login_code("RIYA")
    assert code[ -3:].isdigit()

    code = generate_login_code("  yu-mee!")
    assert code[ -3:].isdigit()

    code = generate_login_code("Vijaysethupathi")
    assert code[-3:].isdigit()