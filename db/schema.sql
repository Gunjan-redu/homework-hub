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

create table assignments(
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	student_id INT NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
	problem_id INT NOT NULL REFERENCES problems(id) ON DELETE RESTRICT,
	assigned_at TIMESTAMPTZ  DEFAULT NOW() NOT NULL,
	marked_complete BOOLEAN DEFAULT FALSE NOT NULL,
	UNIQUE (student_id, problem_id)
);

CREATE TABLE submissions(
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	assignment_id INT NOT NULL REFERENCES assignments(id),
	name VARCHAR(100)  NOT NULL,
	teacher_id INT NOT NULL REFERENCES teachers(id) ON DELETE RESTRICT,
	login_code VARCHAR(20) UNIQUE NOT NULL,
	secret_pair_hash VARCHAR,
	failed_attempts int default 0 NOT NULL,
	locked_until TIMESTAMPTZ
);
