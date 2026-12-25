import random


def generate_login_code(name: str):
    first_name = name.split()[0]
    first_name = "".join(c for c in first_name if c.isalpha())
    if len(first_name) >=12:
        first_name = first_name [ :12]
    code = first_name.upper() + str(random.randint(100, 999))

    return code
