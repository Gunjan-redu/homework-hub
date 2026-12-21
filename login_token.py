import jwt
from pydantic import EmailStr
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import os

load_dotenv()
def create_access_token(id:int) -> str:

    SECRET_KEY = os.getenv('SECRET_KEY')
    now = datetime.now(timezone.utc)
    expiration = now + timedelta(minutes= int(os.getenv('TOKEN_EXPIRE_MINUTES')))
    payload = {
        "sub": str(id),
        "iat": now,
        "exp": expiration
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return  token