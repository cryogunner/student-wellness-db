-- schema.sql
-- MySQL setup for the StudentWell application.
-- Run as a MySQL admin user, e.g.:  mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS student_mental_health_db;

CREATE USER IF NOT EXISTS 'studentuser'@'localhost' IDENTIFIED BY 'studentpass';
GRANT ALL PRIVILEGES ON student_mental_health_db.* TO 'studentuser'@'localhost';
FLUSH PRIVILEGES;

USE student_mental_health_db;

CREATE TABLE IF NOT EXISTS students (
    student_id    INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    age           INT,
    programme     VARCHAR(50),
    sleep_hr      FLOAT,
    stress_level  VARCHAR(20),
    burnout_score FLOAT
);

-- Optional sample data
INSERT INTO students (name, age, programme, sleep_hr, stress_level, burnout_score) VALUES
    ('Zainab', 23, 'MCA', 6.0, 'Low',    90),
    ('Diya',   23, 'MCA', 7.0, 'Medium', 60),
    ('Shivam', 21, 'MCA', 8.0, 'Low',    80),
    ('Surabhi',21, 'MSC', 8.0, 'Low',    70);
