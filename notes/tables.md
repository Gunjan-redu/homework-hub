# Database Design (v2)

Five tables. Relationships:

- One teacher → many students (`students.teacher_id`)
- One teacher → many problems (`problems.teacher_id`)
- Students ↔ problems is many-to-many, through `assignments`
- One assignment → many submissions (`submissions.assignment_id`)

```
teachers
- id                 number, primary key
- name               text
- email              text, unique
- password_hash      text
- status             text: pending / approved / rejected
- is_admin           yes/no
- created_at         date and time

students
- id                 number, primary key
- name               text
- teacher_id         number, foreign key → teachers.id
- login_code         text, unique (stored uppercase)
- secret_pair_hash   text
- failed_attempts    number
- locked_until       date and time, empty unless locked

problems
- id                 number, primary key
- teacher_id         number, foreign key → teachers.id
- title              text
- lesson             text
- assignment_text    text
- rubric_text        text
- created_at         date and time

assignments
- id                 number, primary key
- student_id         number, foreign key → students.id
- problem_id         number, foreign key → problems.id
- assigned_at        date and time
- marked_complete    yes/no
- unique (student_id, problem_id)

submissions
- id                 number, primary key
- assignment_id      number, foreign key → assignments.id
- code               text
- score              number, empty until graded
- feedback           text, empty until graded
- status             text: waiting_for_grading / graded / failed
- flagged            yes/no
- submitted_at       date and time
```

## Design decisions

- **Assignments have their own `id`** so submissions can point to one column.
  The `unique (student_id, problem_id)` rule separately stops the same problem
  being assigned to the same student twice.
- **Submissions don't store `student_id`.** The student is found through the
  assignment (submission → assignment → student). Storing it twice could let the
  two copies disagree.
- **Nothing that can be calculated is stored.** Attempt counts, "completed",
  top performers, hard workers and "not trying" are all calculated with SQL.
