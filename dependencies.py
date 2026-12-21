from typing import Annotated
import jwt
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
import os

load_dotenv()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl= "token")


def get_current_teacher(token: Annotated[str, Depends(oauth2_scheme)]):

    payload = jwt.decode(token,os.getenv("SECRET_KEY"), "HS256" )
    if not payload:
        return
