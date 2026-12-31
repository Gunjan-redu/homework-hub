from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field, StringConstraints
from typing import Annotated
from auth import hash_password, verify_password
from psycopg2.errors import UniqueViolation
from db import get_dashboard, send_teacher_info, get_teacher_by_email, get_pending_teachers, approve_teacher, \
    reject_teacher, get_student_login_code, add_student, fetch_students, add_problem, get_problems, \
    get_student_for_teacher, get_problem_for_teacher, add_assignment, set_student_password, verify_student
from login_token import create_access_token
from fastapi.security import OAuth2PasswordRequestForm
from dependencies import get_current_teacher, get_current_admin

app = FastAPI()

class TeacherCreate(BaseModel):
    name : Annotated[str,StringConstraints(min_length= 3, max_length = 100) ]
    email: Annotated[EmailStr, StringConstraints(max_length=100, strip_whitespace=True)]
    password: Annotated[str, StringConstraints(min_length = 8, max_length=72,strip_whitespace=True)]

class TeacherOut(BaseModel):
    id: int
    name:str
    email: EmailStr
    status: str

class StudentCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]

class ProblemCreate(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=150)]
    lesson: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=150)]
    assignment_text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=3500)]
    rubric_text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=3500)]

class AssignmentCreate(BaseModel):
    student_id: Annotated[int, Field(gt=0)]
    problem_id: Annotated[int, Field(gt=0)]

class StudentCredentials(BaseModel):
    login_code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=4, max_length=20)]
    password: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=72)]



@app.get("/dashboard")
def dashboard(teacher: Annotated[dict, Depends(get_current_teacher)]):
   return  get_dashboard(teacher["id"])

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
def teachers_login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    form.username = form.username.lower()
    res = get_teacher_by_email(form.username)
    if res:
        if verify_password(res["password_hash"], form.password):
            if res["status"] == 'approved':
                token = create_access_token(res["id"], "teacher")
                return {
                    "access_token": token,
                    "token_type": "bearer"
                }
            elif res["status"] == 'pending':
                raise HTTPException(status_code=403, detail="Account not approved yet. Wait for a few more hours.")
            else:
                raise HTTPException(status_code=403, detail="Account rejected")



    raise HTTPException(status_code=401,detail = "Email or Password is incorrect.")

@app.get("/admin/teachers/pending")
def teachers_pending(teacher : Annotated[dict, Depends(get_current_admin)]):
    return get_pending_teachers()

@app.post("/admin/teachers/{teacher_id}/approve", response_model=TeacherOut)
def admin_approve_teacher(teacher_id:int,  admin : Annotated[dict, Depends(get_current_admin)]):

    res = approve_teacher(teacher_id)
    if not res:
        raise HTTPException(status_code=404, detail="This id doesn't exist")
    return res

@app.post("/admin/teachers/{teacher_id}/reject", response_model=TeacherOut)
def admin_reject_teacher(teacher_id:int,  admin : Annotated[dict, Depends(get_current_admin)]):

    res = reject_teacher(teacher_id)
    if not res:
        raise HTTPException(status_code=404, detail="This id doesn't exist")
    return res

@app.post("/students")
def create_student(student:StudentCreate, teacher: Annotated[dict, Depends(get_current_teacher)]):
    try:
      login_code = get_student_login_code(student.name)
      student =  add_student(student.name, teacher["id"], login_code)
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Couldn't generate the login code. Please try again.")
    except UniqueViolation:
        raise HTTPException(status_code= 409, detail="Login code not available anymore. Please try again")

    return student

@app.get("/students")
def show_students(teacher: Annotated[dict, Depends(get_current_teacher)]):
    students = fetch_students(teacher["id"])
    
    return students


@app.post("/problems", status_code=201)
def create_problem(problem: ProblemCreate, teacher: Annotated[dict, Depends(get_current_teacher)]):
    return add_problem(teacher["id"], problem.title, problem.lesson, problem.rubric_text, problem.assignment_text )

@app.get("/problems")
def show_problems(teacher: Annotated[dict, Depends(get_current_teacher)]):
    return get_problems(teacher["id"])

@app.post("/assignments", status_code=201)
def create_assignment(assignment: AssignmentCreate, teacher:Annotated[dict, Depends(get_current_teacher)]):

    student=get_student_for_teacher(teacher["id"],assignment.student_id)
    if not student:
        raise HTTPException(status_code= 404, detail= "Student not found" )

    problem = get_problem_for_teacher(teacher["id"], assignment.problem_id)
    if not problem:
        raise HTTPException(status_code= 404, detail= "Problem not found" )

    try:
       return add_assignment(assignment.student_id, assignment.problem_id )
    except UniqueViolation:
      raise HTTPException(status_code= 409 , detail= "This problem is already assigned to this student")


@app.post("/students/setup")
def student_first_login(studentCredentials:StudentCredentials):
    studentCredentials.login_code = studentCredentials.login_code.upper()
    student = verify_student(studentCredentials.login_code)
    if not student:
        raise HTTPException(status_code=404, detail="Invalid login code")
    student = set_student_password(studentCredentials.login_code,studentCredentials.password)
    if not student:
        raise HTTPException(status_code= 409, detail= "This student already signed up")
    return student

