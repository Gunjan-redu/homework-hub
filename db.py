import random
from http.client import HTTPException

import psycopg2
from dotenv import load_dotenv
import os

from psycopg2.errors import UniqueViolation
from psycopg2.extras import RealDictCursor

from auth import hash_password
from login_codes import generate_login_code

load_dotenv()

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
curr = conn.cursor(cursor_factory=RealDictCursor)


def get_dashboard(teacher_id: int):
    try:
        curr.execute('''
            SELECT students.name,
                   problems.title,
                   COUNT(submissions.id)  AS attempts,
                   MAX(submissions.score) AS best_score,
                   CASE
                       WHEN MAX(submissions.score) = 10 OR assignments.marked_complete = true THEN 'completed'
                       WHEN COUNT(submissions.id) = 0 THEN 'not started'
                       WHEN MAX(submissions.score) IS NULL THEN 'not graded yet'
                       ELSE 'attempted'
                   END AS status
            FROM assignments
            LEFT JOIN submissions ON assignments.id = submissions.assignment_id
            INNER JOIN students   ON assignments.student_id = students.id
            INNER JOIN problems   ON assignments.problem_id = problems.id
            WHERE students.teacher_id = %s
            GROUP BY assignments.id, students.name, problems.title;
        ''', (teacher_id,))
        return curr.fetchall()
    except psycopg2.Error:
        conn.rollback()
        raise

def send_teacher_info(name: str, email: str, hashed_pw: str):
    try:
        curr.execute(
            """INSERT INTO teachers (name, email, password_hash)
               VALUES (%s, %s, %s)
               RETURNING id, name, email, status""",
            (name, email, hashed_pw),
        )
        new_teacher = curr.fetchone()
        conn.commit()
        return new_teacher
    except psycopg2.Error:
        conn.rollback()
        raise          # pass the error on to the endpoint

def get_teacher_by_email(email: str):
    try:
        curr.execute("""SELECT id, password_hash,status, is_admin FROM teachers WHERE email = %s""", (email,))
        teacher = curr.fetchone()
        return teacher
    except psycopg2.Error:
        conn.rollback()
        raise

def get_teacher_by_id(id: int):
    try:
        curr.execute('''SELECT id, name, email, status, is_admin FROM teachers WHERE id = %s''', (id,))
        teacher = curr.fetchone()
        return  teacher
    except psycopg2.Error:
        conn.rollback()
        raise

def get_pending_teachers():
    try:
        curr.execute('''
            SELECT id, name, email 
            FROM teachers
            WHERE status = 'pending'
        ''')
        pending_teachers = curr.fetchall()
        return pending_teachers
    except psycopg2.Error:
        conn.rollback()
        raise

def approve_teacher(teacher_id:int):
    try:
        curr.execute('''
            UPDATE teachers
            SET status = 'approved'
            WHERE id = %s
            RETURNING id, name, email, status
        ''', (teacher_id,))
        teacher = curr.fetchone()
        conn.commit()

        return teacher
    except psycopg2.Error:
        conn.rollback()
        raise

def reject_teacher(teacher_id:int):
    try:
        curr.execute('''
            UPDATE teachers
            SET status = 'rejected'
            WHERE id = %s
            RETURNING id, name, email, status
        ''', (teacher_id,))
        teacher = curr.fetchone()
        conn.commit()

        return teacher
    except psycopg2.Error:
        conn.rollback()
        raise

MAX_CODE_ATTEMPTS = 5

def get_student_login_code(student_name: str):
    try:
        for _ in range(MAX_CODE_ATTEMPTS):
            code = generate_login_code(student_name)
            curr.execute(
                "SELECT EXISTS (SELECT 1 FROM students WHERE login_code = %s)",
                (code,),
            )
            if not curr.fetchone()["exists"]:
                return code
    except psycopg2.Error:
        conn.rollback()
        raise

    # Only reached if all 5 codes were already taken
    raise RuntimeError("Could not generate a unique login code")

def add_student(student_name: str, teacher_id:int, login_code:str):
    try:
        curr.execute('''INSERT INTO students (name, teacher_id, login_code) VALUES ( %s, %s, %s) RETURNING id, name, login_code''',  (student_name, teacher_id, login_code))
        student = curr.fetchone()
        conn.commit()
        return student
    except psycopg2.Error:
        conn.rollback()
        raise

def fetch_students(teacher_id: int):
    try:
        curr.execute('''SELECT id, name, login_code FROM students WHERE teacher_id = %s ORDER BY name''', (teacher_id,))
        students = curr.fetchall()
        return students

    except psycopg2.Error:
        conn.rollback()
        raise

def add_problem(teacher_id, title, lesson, rubric_text, assignment_text ):
    try:
        curr.execute('''
        INSERT INTO problems
        (teacher_id, title, lesson, rubric_text, assignment_text)
        VALUES (%s, %s, %s, %s, %s )
        RETURNING id, title
        ''', (teacher_id, title, lesson, rubric_text, assignment_text))
        problem = curr.fetchone()
        conn.commit()
        return  problem

    except psycopg2.Error:
        conn.rollback()
        raise

def get_problems(teacher_id:int):
    try:
        curr.execute('''SELECT id, title, lesson, created_at
                        FROM problems
                        WHERE teacher_id = %s
                        ORDER BY created_at DESC''', (teacher_id,))
        problems = curr.fetchall()
        return  problems
    except psycopg2.Error:
        conn.rollback()
        raise

def get_student_for_teacher(teacher_id:int,student_id:int):
    try:
       curr.execute('''SELECT id FROM students WHERE teacher_id = %s AND id = %s''', (teacher_id, student_id))
       student = curr.fetchone()

       return student

    except psycopg2.Error:
        conn.rollback()
        raise

def get_problem_for_teacher(teacher_id:int, problem_id:int):
    try:
       curr.execute('''SELECT id FROM problems WHERE teacher_id = %s AND id = %s''', (teacher_id, problem_id))
       problem = curr.fetchone()

       return problem

    except psycopg2.Error:
        conn.rollback()
        raise


def add_assignment(student_id:int, problem_id:int ):
    try:
        curr.execute('''INSERT INTO assignments (student_id, problem_id ) VALUES (%s, %s) RETURNING *''', (student_id, problem_id))
        assignment =  curr.fetchone()
        conn.commit()
        return assignment

    except psycopg2.Error:
        conn.rollback()
        raise

def verify_student(username:str):
    try:
        curr.execute("""SELECT id FROM students WHERE login_code = %s""", (username,))
        student = curr.fetchone()
        return student
    except psycopg2.Error:
        conn.rollback()
        raise

def set_student_password(student_id: str, password: str):
    hashed_password = hash_password(password)
    try:
        curr.execute("""UPDATE students SET secret_pair_hash = %s WHERE login_code = %s AND  secret_pair_hash IS NULL RETURNING id, name""",(hashed_password, student_id))
        student = curr.fetchone()
        conn.commit()
        return student
    except psycopg2.Error:
        conn.rollback()
        raise