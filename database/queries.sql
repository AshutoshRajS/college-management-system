--Query 1 — Retrieve students with departments
SELECT
    s.id,
    s.name,
    s.email,
    d.name AS department
FROM students AS s
LEFT JOIN departments AS d
    ON s.department_id = d.id
ORDER BY s.id;

--Query 2 — Count students in each department
SELECT
    d.name AS department,
    COUNT(s.id) AS total_students
FROM departments AS d
LEFT JOIN students AS s
    ON d.id = s.department_id
GROUP BY d.id, d.name
ORDER BY total_students DESC;

--Query 3 — Retrieve courses enrolled by students
SELECT
    s.name AS student,
    c.name AS course,
    sem.name AS semester
FROM enrollments AS e
JOIN students AS s
    ON e.student_id = s.id
JOIN courses AS c
    ON e.course_id = c.id
JOIN semesters AS sem
    ON e.semester_id = sem.id
ORDER BY s.name;

--Query 4 — Calculate attendance percentage
SELECT
    s.name AS student,
    c.name AS course,

    COUNT(a.id) AS total_classes,

    SUM(
        CASE
            WHEN a.status = 'present' THEN 1
            ELSE 0
        END
    ) AS present_classes,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN a.status = 'present' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(a.id), 0),
        2
    ) AS attendance_percentage

FROM enrollments AS e

JOIN students AS s
    ON e.student_id = s.id

JOIN courses AS c
    ON e.course_id = c.id

LEFT JOIN attendance AS a
    ON e.id = a.enrollment_id

GROUP BY e.id, s.name, c.name;

--Query 5 — Calculate examination percentages
SELECT
    s.name AS student,
    c.name AS course,
    r.exam_type,
    r.marks,
    r.max_marks,

    ROUND(
        r.marks / r.max_marks * 100,
        2
    ) AS percentage

FROM results AS r

JOIN enrollments AS e
    ON r.enrollment_id = e.id

JOIN students AS s
    ON e.student_id = s.id

JOIN courses AS c
    ON e.course_id = c.id;

--Query 6 — Retrieve dashboard statistics
SELECT
    (SELECT COUNT(*) FROM students)
        AS total_students,

    (SELECT COUNT(*) FROM departments)
        AS total_departments,

    (SELECT COUNT(*) FROM courses)
        AS total_courses,

    (SELECT COUNT(*) FROM enrollments)
        AS total_enrollments,

    (SELECT COUNT(*) FROM students
        WHERE verified = TRUE)
        AS verified_students;