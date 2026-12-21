from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
from typing import Annotated
from auth import hash_password, verify_password
from psycopg2.errors import UniqueViolation

from db import get_dashboard, send_teacher_info, get_teacher_by_email
from login_token import create_access_token

app = FastAPI()

class TeacherCreate(BaseModel):
    name : Annotated[str,Field(min_length= 3, max_length = 100) ]
    email: Annotated[EmailStr, Field(max_length=100)]
    password: Annotated[str, Field(min_length = 8, max_length=72)]

class TeacherOut(BaseModel):
    id: int
    name:str
    email: EmailStr
    status: str

class TeacherLogin(BaseModel):
    email: Annotated[EmailStr, Field(max_length=100) ]
    password: Annotated[str, Field(max_length= 72)]

@app.get("/dashboard")
def dashboard():
   return  get_dashboard()

@app.post("/teachers/signup", response_model=TeacherOut)
def teachers_signup(teacher: TeacherCreate):
    hashed_pw = hash_password(teacher.password)
    email = teacher.email.lower()

    try:
        return send_teacher_info(teacher.name, email, hashed_pw)
    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        )


@app.post("/teachers/login")
def teachers_login(teacher: TeacherLogin):
    teacher.email = teacher.email.lower()
    res = get_teacher_by_email(teacher.email)
    if res:
        if verify_password(res["password_hash"], teacher.password):
            if res["status"] == 'approved':
                token = create_access_token(res["id"])
                return {
                    "access_token": token,
                    "token_type": "bearer"
                }
            elif res["status"] == 'pending':
                raise HTTPException(status_code=403, detail="Account not approved yet. Wait for a few more hours.")
            else:
                raise HTTPException(status_code=403, detail="Account rejected")



    raise HTTPException(status_code=401,detail = "Email or Password is incorrect.")

