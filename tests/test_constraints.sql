-- ==========================================
-- College Management System
-- Database Constraint Tests
-- ==========================================

USE college_dev;

-- Prevent accidental persistence of test data
START TRANSACTION;

-- Test 1: CHECK constraint (Age)
-- Expected error: 3819

INSERT INTO students (name, city, email, age)
VALUES ('Test Student', 'Delhi', 'test@example.com', 16);


-- Test 2: UNIQUE constraint (Email)
-- Expected error: 1062

INSERT INTO students (name, city, email, age)
VALUES ('Test Student', 'Delhi', 'rahul@example.com', 22);


-- Test 3: FOREIGN KEY constraint
-- Expected error: 1452

INSERT INTO students
    (name, city, email, age, department_id)
VALUES
    ('Test Student', 'Delhi', 'test@example.com', 22, 9999);


-- Test 4: Composite UNIQUE constraint
-- Expected error: 1062

INSERT INTO enrollments
    (student_id, course_id, semester_id)
VALUES
    (1, 1, 1);


-- Test 5: CHECK constraint (Marks)
-- Expected error: 3819

INSERT INTO results
    (enrollment_id, exam_type, marks, max_marks)
VALUES
    (1, 'quiz', 60, 50);


-- Undo any unexpectedly successful inserts
ROLLBACK;