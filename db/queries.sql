-- Teacher dashboard: one row per assignment, including not-started ones
SELECT students.name,
       problems.title,
       COUNT(submissions.id)  AS attempts,
       MAX(submissions.score) AS best_score,
       CASE
	    WHEN MAX(submissions.score) = 10 OR assignments.marked_complete = true  THEN 'completed'
		WHEN COUNT(submissions.id) = 0 THEN 'not started'
		WHEN COUNT(submissions.id) > 0 AND MAX(submissions.score) IS  NULL THEN 'not graded yet'
		WHEN MAX(submissions.score) >= 0 AND MAX(submissions.score) < 10 THEN 'attempted'
		END AS status
FROM assignments
LEFT JOIN submissions ON assignments.id = submissions.assignment_id
INNER JOIN students   ON assignments.student_id = students.id
INNER JOIN problems   ON assignments.problem_id = problems.id
GROUP BY assignments.id, students.name, problems.title;
UPDATE assignments SET marked_complete = true
WHERE problem_id = (SELECT id FROM problems WHERE title = 'Contact Book');