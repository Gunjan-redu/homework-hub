create table teachers(
	id INT  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	name VARCHAR(100)  NOT NULL,
	email VARCHAR(100) UNIQUE NOT NULL,
	password_hash VARCHAR NOT NULL,
	status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')) NOT NULL,
	is_admin boolean DEFAULT False NOT NULL,
	created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

CREATE TABLE students(
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	name VARCHAR(100) NOT NULL,
	teacher_id INT NOT NULL REFERENCES teachers(id) ON DELETE RESTRICT,
	login_code VARCHAR(20) UNIQUE NOT NULL,
	secret_pair_hash VARCHAR,
	failed_attempts int default 0 NOT NULL,
	locked_until TIMESTAMPTZ
);

CREATE TABLE problems(
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	teacher_id INT NOT NULL REFERENCES teachers(id) ON DELETE RESTRICT,
	title VARCHAR(150) NOT NULL,
	lesson VARCHAR(150) NOT NULL,
	assignment_text VARCHAR NOT NULL,
	rubric_text VARCHAR NOT NULL,
	created_at TIMESTAMPTZ  DEFAULT NOW() NOT NULL

);

CREATE TABLE submissions (
    id            INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    assignment_id INT NOT NULL REFERENCES assignments(id) ON DELETE RESTRICT,
    code          TEXT NOT NULL,
    score         INT CHECK (score BETWEEN 0 AND 10),
    feedback      TEXT,
    status        VARCHAR(30) NOT NULL DEFAULT 'waiting_for_grading'
                  CHECK (status IN ('waiting_for_grading', 'graded', 'failed')),
    flagged       BOOLEAN NOT NULL DEFAULT FALSE,
    submitted_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

