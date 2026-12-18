from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
from typing import Annotated
from auth import hash_password
from psycopg2.errors import UniqueViolation

from db import get_dashboard, send_teacher_info

app = FastAPI()

class TeacherCreate(BaseModel):
    name : Annotated[str,Field(min_length= 3, max_length = 100) ]
    email: Annotated[EmailStr, Field(max_length=100)]
    password: Annotated[str, Field(min_length = 8)]

class TeacherOut(BaseModel):
    id: int
    name:str
    email: EmailStr
    status: str

class TeacherLogin(BaseModel):
    email: Annotated[EmailStr, Field(max_length=100) ]
    password: Annotated[str, Field(max_length= 100)]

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
