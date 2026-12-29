# Homework Hub

A homework platform for one-on-one coding classes. Teachers assign problems to
their students, students submit their Python code, and an AI grader scores it
and explains what to fix. Teachers can see who is doing well, who is trying,
and who hasn't started.

> **Status:** the teacher side is complete. The student side and the AI grader
> integration are being built next.

## The problem

I teach coding to students from around 6 years old up to 12th grade. We used to
use platforms like Replit, which let students create and save as many projects as
they wanted, for free, in many languages. That changed: Replit introduced a paid
plan, and free accounts can no longer create new projects. The same thing has been
happening with other platforms too.

So we switched our students to Visual Studio Code. They love working in it, but
there's a catch: after doing their homework, students are supposed to submit a
link to it, and VS Code doesn't give you a link. As a result, teachers can't easily
tell who did their homework, who tried and got stuck, and who didn't try at all.

Homework Hub removes the need for a link. Students submit their Python file
directly, and an AI grader assesses it, gives a score out of 10, and helps them
understand what they did wrong.

It's built for both sides:
- **Teachers** can keep track of which students are doing well, and who isn't
  submitting homework at all.
- **Students** can submit whenever they want, and if something is wrong, the AI
  is there to help them fix it.

## What it does

### Teachers (built)
- Sign up, and log in once an admin has approved the account
- Add students; each student gets an auto-generated login code (e.g. `RIYA452`)
- Create homework problems, each with its own assignment text and rubric
- Assign problems to individual students
- See a dashboard of every assigned problem: attempts, best score, and status
  (*not started / attempted / not graded yet / completed*)

### Admin (built)
- See teachers waiting for approval
- Approve or reject them

### Students (next)
- Log in with their login code and a secret animal–fruit pair
- See the problems assigned to them
- Submit a `.py` file and get a score and feedback from the AI grader
- Resubmit as many times as they want until they get it right

## Design decisions

**One-on-one, not classes.** I mostly teach one-on-one, and even in my group
lessons, every student works at a different pace. When a fast student finishes,
I don't want them waiting for the others. I want to give them more to do, while
still supporting the student who needs more time. I was a slow learner myself
when I started programming, so I care about both. That's why problems are
assigned to individual students: a student who's ready for more can be given more.

**Login codes and an animal–fruit pair instead of passwords.** My students start
from around 6–8 years old, and they forget passwords easily. A short login code
(first name + 3 digits) and a pair of pictures they choose themselves is much
easier for them to remember.

**Teachers need admin approval.** I don't want random people signing up as
teachers. Every new teacher account starts as `pending` until an admin approves it.

**"Completed" means 10/10, or the teacher says so.** The system is lenient on
purpose. It's about supporting students when they need help, so they don't get
frustrated and give up. There's no limit on attempts, and the AI is always there
to help, so 10/10 is a fair bar. Because the AI grader can vary by about a point
between runs, a teacher can also mark a problem complete themselves.

**Teachers get 404, not 403, for other teachers' data.** If a teacher tries to use
a student or problem that belongs to someone else, the answer is "not found". As
far as that teacher is concerned, that student doesn't exist. A 403 would reveal
that it does exist.

**`ON DELETE RESTRICT`.** Deleting a teacher, student, or problem that still has
linked data is refused by the database. Students' homework history is valuable,
and it should never be lost by accident.

## Tech stack

- **FastAPI** — API and automatic docs at `/docs`
- **PostgreSQL** — five tables: teachers, students, problems, assignments, submissions
- **psycopg2** — raw SQL with parameters (no ORM)
- **bcrypt** — password hashing
- **PyJWT** — login tokens (HS256)
- **Pydantic** — request validation
- **pytest** — tests

## Running it locally

**1. Start PostgreSQL** (with Docker):
```bash
docker run --name homework-db -e POSTGRES_PASSWORD=secret -p 5432:5432 -d postgres:16
```

**2. Create the database and tables:**
```bash
docker exec -i homework-db psql -U postgres -c "CREATE DATABASE homework_portal;"
docker exec -i homework-db psql -U postgres -d homework_portal < db/schema.sql
```
(On Windows PowerShell, use
`Get-Content db/schema.sql | docker exec -i homework-db psql -U postgres -d homework_portal`
for the second line.)

**3. Install dependencies:**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

**4. Create `.env`** from `.env.example`:
```
DATABASE_URL=postgresql://postgres:secret@localhost:5432/homework_portal
SECRET_KEY=<a long random string>
TOKEN_EXPIRE_MINUTES=4320
```
Generate a secret key with:
`python -c "import secrets; print(secrets.token_hex(32))"`

**5. Run the app:**
```bash
uvicorn main:app --reload
```
Open http://127.0.0.1:8000/docs.

**6. Make yourself the admin.** Sign up through `/docs`, then in the database:
```sql
UPDATE teachers SET status = 'approved', is_admin = true WHERE email = 'you@example.com';
```
Use **Authorize** in `/docs` to log in. Enter your email in the `username` field.

## API endpoints

| Method | Endpoint | Who can use it | What it does |
|---|---|---|---|
| POST | `/teachers/signup` | Anyone | Create a teacher account (starts as `pending`) |
| POST | `/teachers/login` | Approved teachers | Returns a JWT access token |
| GET | `/admin/teachers/pending` | Admin | List teachers waiting for approval |
| POST | `/admin/teachers/{teacher_id}/approve` | Admin | Approve a teacher |
| POST | `/admin/teachers/{teacher_id}/reject` | Admin | Reject a teacher |
| POST | `/students` | Teacher | Add a student; returns their login code |
| GET | `/students` | Teacher | List your students |
| POST | `/problems` | Teacher | Create a problem (assignment text + rubric) |
| GET | `/problems` | Teacher | List your problems |
| POST | `/assignments` | Teacher | Assign one of your problems to one of your students |
| GET | `/dashboard` | Teacher | Progress for every assigned problem |

Teachers only ever see and change their own students, problems, and assignments.

## Tests

```bash
pytest -v
```

23 tests, covering the parts that don't need a database:

- **Login codes** (`tests/test_login_codes.py`) — uppercase, first name only,
  punctuation removed, long names trimmed, always 3 digits, fits the database column
- **Password hashing** (`tests/test_auth.py`) — the right password verifies, wrong
  or differently-cased passwords don't, every hash is unique (salted), and a broken
  stored hash returns `False` instead of crashing
- **Login tokens** (`tests/test_login_token.py`) — the token decodes back to the
  right teacher, contains only `sub`, `iat` and `exp`, expires on time, and is
  rejected if signed with the wrong secret, expired, or tampered with

## What's next

The student side: student login, seeing their assigned problems, and submitting
code. Submissions will be graded by my
[AI homework grader](https://github.com/Gunjan-redu/homework-grader), running
each student's code in an isolated environment.
