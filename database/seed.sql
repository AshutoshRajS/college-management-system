USE college_dev;

START TRANSACTION;


INSERT INTO departments (name, code)
VALUES
    ('Computer Science', 'CSE'),
    ('Artificial Intelligence', 'AI'),
    ('Electrical Engineering', 'EE'),
    ('Mechanical Engineering', 'ME'),
    ('Civil Engineering', 'CE');

INSERT INTO students
    (name, city, email, age, verified, department_id)
VALUES
    ('Rahul Kumar', 'Patna', 'rahul@example.com', 22, TRUE, 1),
    ('Aman Singh', 'Delhi', 'aman@example.com', 21, FALSE, 1),
    ('Priya Sharma', 'Mumbai', 'priya@example.com', 23, TRUE, 2),
    ('Ravi Verma', 'Ranchi', 'ravi@example.com', 20, FALSE, 3),
    ('Sneha Gupta', 'Kolkata', 'sneha@example.com', 22, TRUE, 2),
    ('Rohit Yadav', 'Lucknow', 'rohit@example.com', 24, TRUE, 4),
    ('Anjali Mishra', 'Patna', 'anjali@example.com', 21, TRUE, 1),
    ('Vikash Raj', 'Gaya', 'vikash@example.com', 22, FALSE, 5),
    ('Neha Singh', 'Delhi', 'neha@example.com', 20, TRUE, 2),
    ('Aditya Das', 'Bhubaneswar', 'aditya@example.com', 23, TRUE, 3);


INSERT INTO courses
    (code, name, credits, department_id)
VALUES
    ('CS101', 'Database Management Systems', 4, 1),
    ('CS102', 'Python Programming', 3, 1),
    ('CS103', 'Operating Systems', 4, 1),
    ('AI101', 'Machine Learning', 4, 2),
    ('AI102', 'Deep Learning', 4, 2),
    ('EE101', 'Digital Electronics', 3, 3),
    ('ME101', 'Thermodynamics', 4, 4),
    ('CE101', 'Structural Engineering', 4, 5);

INSERT INTO semesters
    (name, start_date, end_date)
VALUES
    ('Autumn 2026', '2026-07-20', '2026-12-15'),
    ('Spring 2027', '2027-01-05', '2027-05-15');


INSERT INTO enrollments
    (student_id, course_id, semester_id)
VALUES
    (1, 1, 1),
    (1, 2, 1),
    (2, 1, 1),
    (2, 3, 1),
    (3, 4, 1),
    (3, 5, 1),
    (4, 6, 1),
    (5, 4, 1),
    (6, 7, 1),
    (7, 1, 1),
    (8, 8, 1),
    (9, 5, 1),
    (10, 6, 1);


INSERT INTO attendance
    (enrollment_id, attendance_date, status)
VALUES
    (1, '2026-11-25', 'present'),
    (1, '2026-11-26', 'present'),
    (1, '2026-11-27', 'absent'),
    (2, '2026-11-25', 'present'),
    (3, '2026-11-25', 'late'),
    (4, '2026-11-25', 'present'),
    (5, '2026-11-25', 'present'),
    (6, '2026-11-25', 'absent'),
    (7, '2026-11-25', 'present'),
    (8, '2026-11-25', 'present');

INSERT INTO results
    (enrollment_id, exam_type, marks, max_marks)
VALUES
    (1, 'midterm', 42, 50),
    (2, 'midterm', 45, 50),
    (3, 'midterm', 35, 50),
    (4, 'midterm', 39, 50),
    (5, 'midterm', 48, 50),
    (6, 'midterm', 46, 50),
    (7, 'midterm', 38, 50),
    (8, 'midterm', 44, 50);

COMMIT;