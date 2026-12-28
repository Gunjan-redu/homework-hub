import bcrypt

def hash_password(password: str):
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password  =bcrypt.hashpw(password_bytes, salt)

    return hashed_password.decode('utf-8')


def verify_password(password_hash: str, typed_password: str) -> bool:
    try:
        return bcrypt.checkpw(typed_password.encode('utf-8'), password_hash.encode('utf-8'))
    except ValueError:
        return False

