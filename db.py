import psycopg2
from dotenv import load_dotenv
import os
from psycopg2.extras import RealDictCursor

load_dotenv()

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
curr = conn.cursor(cursor_factory=RealDictCursor)



def get_dashboard():
    curr.execute('''SELECT students.name,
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
    GROUP BY assignments.id, students.name, problems.title;''')
    return curr.fetchall()