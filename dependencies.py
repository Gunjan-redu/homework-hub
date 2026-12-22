from typing import Annotated
import jwt
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
import os
from db import get_teacher_by_id

load_dotenv()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl= "teachers/login")


def get_current_teacher(token: Annotated[str, Depends(oauth2_scheme)]):
    try:
        payload = jwt.decode(token,os.getenv("SECRET_KEY"), algorithms=["HS256"] )
        sub = payload.get("sub")
        if sub is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        teacher_id = int(payload.get("sub"))
        res =   get_teacher_by_id(teacher_id)
        if not res:
            raise HTTPException(status_code= 401, detail="Invalid teacher")
        elif res["status"] == "pending":
            raise HTTPException(status_code= 403, detail="Account not approved yet")
        elif res["status"] == "rejected":
            raise HTTPException(status_code= 403, detail="Account rejected")
        else:
            return res
    except jwt.InvalidTokenError:
        raise HTTPException(status_code= 401, detail="Invalid  Token")
    