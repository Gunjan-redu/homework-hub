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