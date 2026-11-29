-- =============================================
-- College Management System
-- Database Schema
-- =============================================

-- 1. Database initialization
CREATE DATABASE IF NOT EXISTS college_dev
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE college_dev;

-- 2. Departments table
CREATE TABLE departments (
    id INT AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10) NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_departments
        PRIMARY KEY (id),

    CONSTRAINT uq_departments_name
        UNIQUE (name),

    CONSTRAINT uq_departments_code
        UNIQUE (code)
);

-- 3. Students table
CREATE TABLE students (
    id INT AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    city VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    verified BOOLEAN NOT NULL DEFAULT FALSE,
    department_id INT,
    country VARCHAR(50) DEFAULT 'India',

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_students
        PRIMARY KEY (id),

    CONSTRAINT uq_students_email
        UNIQUE (email),

    CONSTRAINT chk_students_age
        CHECK (age >= 18),

    CONSTRAINT fk_students_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- 4. Courses table
CREATE TABLE courses (
    id INT AUTO_INCREMENT,
    code VARCHAR(15) NOT NULL,
    name VARCHAR(100) NOT NULL,
    credits INT NOT NULL,
    department_id INT NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_courses
        PRIMARY KEY (id),

    CONSTRAINT uq_courses_code
        UNIQUE (code),

    CONSTRAINT chk_courses_credits
        CHECK (credits BETWEEN 1 AND 6),

    CONSTRAINT fk_courses_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 5. Semesters table
CREATE TABLE semesters (
    id INT AUTO_INCREMENT,
    name VARCHAR(30) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,

    CONSTRAINT pk_semesters
        PRIMARY KEY (id),

    CONSTRAINT uq_semesters_name
        UNIQUE (name),

    CONSTRAINT chk_semesters_dates
        CHECK (end_date > start_date)
);

-- 6. Enrollments table
CREATE TABLE enrollments (
    id INT AUTO_INCREMENT,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    semester_id INT NOT NULL,

    enrolled_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_enrollments
        PRIMARY KEY (id),

    CONSTRAINT uq_enrollments_student_course_semester
        UNIQUE (student_id, course_id, semester_id),

    CONSTRAINT fk_enrollments_student
        FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_enrollments_course
        FOREIGN KEY (course_id)
        REFERENCES courses(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_enrollments_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 7. Attendance table
CREATE TABLE attendance (
    id INT AUTO_INCREMENT,
    enrollment_id INT NOT NULL,
    attendance_date DATE NOT NULL,

    status ENUM(
        'present',
        'absent',
        'late',
        'excused'
    ) NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_attendance
        PRIMARY KEY (id),

    CONSTRAINT uq_attendance_enrollment_date
        UNIQUE (enrollment_id, attendance_date),

    CONSTRAINT fk_attendance_enrollment
        FOREIGN KEY (enrollment_id)
        REFERENCES enrollments(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 8. Results table
CREATE TABLE results (
    id INT AUTO_INCREMENT,
    enrollment_id INT NOT NULL,

    exam_type ENUM(
        'assignment',
        'quiz',
        'midterm',
        'endterm'
    ) NOT NULL,

    marks DECIMAL(6,2) NOT NULL,
    max_marks DECIMAL(6,2) NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_results
        PRIMARY KEY (id),

    CONSTRAINT chk_results_max_marks
        CHECK (max_marks > 0),

    CONSTRAINT chk_results_marks
        CHECK (marks >= 0 AND marks <= max_marks),

    CONSTRAINT fk_results_enrollment
        FOREIGN KEY (enrollment_id)
        REFERENCES enrollments(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 9. Database indexes
CREATE INDEX idx_students_name
    ON students(name);

CREATE INDEX idx_students_city
    ON students(city);

CREATE INDEX idx_attendance_date
    ON attendance(attendance_date);

CREATE INDEX idx_results_exam_type
    ON results(exam_type);