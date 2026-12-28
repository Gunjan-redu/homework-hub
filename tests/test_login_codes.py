from auth import hash_password
from login_codes import generate_login_code


def test_ends_with_three_digits():
    code = generate_login_code("Riya")
    assert code[-3:].isdigit()
    assert 100 <= int(code[-3:]) <= 999


def test_uppercases_name():
    code = generate_login_code("riya")
    assert code[:-3] == "RIYA"


def test_uses_first_name_only():
    code = generate_login_code("Riya Sharma")
    assert code[:-3] == "RIYA"


def test_removes_spaces_and_punctuation():
    code = generate_login_code("  yu-mee!")
    assert code[:-3] == "YUMEE"


def test_trims_long_names_to_12_letters():
    code = generate_login_code("Vijaysethupathi")
    assert code[:-3] == "VIJAYSETHUPA"


def test_code_fits_database_column():
    code = generate_login_code("Vijaysethupathi")
    assert len(code) <= 20   # login_code is VARCHAR(20)
