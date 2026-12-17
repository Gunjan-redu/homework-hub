-- Teacher dashboard: one row per assignment, including not-started ones
SELECT students.name,
       problems.title,
       COUNT(submissions.id)  AS attempts,
       MAX(submissions.score) AS best_score
FROM assignments
LEFT JOIN submissions ON assignments.id = submissions.assignment_id
INNER JOIN students   ON assignments.student_id = students.id
INNER JOIN problems   ON assignments.problem_id = problems.id
GROUP BY assignments.id, students.name, problems.title;