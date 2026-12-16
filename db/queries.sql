-- Teacher dashboard: one row per assignment, with attempts and best score

SELECT students.name, problems.title,max(submissions.score) AS max_score, count(*) AS attempts
FROM assignments
INNER JOIN submissions
ON assignments.id = submissions.assignment_id
INNER JOIN students
ON assignments.student_id = students.id
INNER JOIN problems
ON assignments.problem_id  = problems.id
GROUP BY submissions.assignment_id, name, problems.title;