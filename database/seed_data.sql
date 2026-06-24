-- ============================================================
-- Seed Data for AI Voice Parent System
-- Run after: python app.py  (which creates tables)
-- ============================================================

-- School
INSERT INTO schools (name, address, phone) VALUES
('Sri Venkateswara High School', 'Hyderabad, Telangana', '9000000001');

-- Teacher
INSERT INTO teachers (name, email, password_hash, subject, school_id) VALUES
('Mrs. Srivalli', 'srivalli@school.com',
 'pbkdf2:sha256:600000$abc$hashedpassword',   -- use python to generate real hash
 'Mathematics', 1);

-- Parents (phone is login key)
INSERT INTO parents (name, phone, preferred_language, is_verified) VALUES
('Ramaiah',    '9876543210', 'te', 1),
('Saraswathi', '9876543211', 'te', 1),
('Raju',       '9876543212', 'hi', 1);

-- Students
INSERT INTO students (student_id, name, class_name, section, roll_number, parent_id, school_id) VALUES
('STU001', 'Arjun Ramaiah',     '5', 'A', '01', 1, 1),
('STU002', 'Priya Saraswathi',  '6', 'B', '02', 2, 1),
('STU003', 'Vikram Raju',       '4', 'A', '03', 3, 1);

-- Attendance for STU001 (last 10 days)
INSERT INTO attendance (student_id, date, status) VALUES
(1, '2025-01-01', 'present'),
(1, '2025-01-02', 'present'),
(1, '2025-01-03', 'absent'),
(1, '2025-01-06', 'present'),
(1, '2025-01-07', 'present'),
(1, '2025-01-08', 'late'),
(1, '2025-01-09', 'present'),
(1, '2025-01-10', 'present'),
(1, '2025-01-13', 'absent'),
(1, '2025-01-14', 'present');

-- Marks for STU001
INSERT INTO marks (student_id, subject, exam_type, marks, max_marks, exam_date) VALUES
(1, 'Mathematics', 'unit_test', 85, 100, '2025-01-10'),
(1, 'Science',     'unit_test', 78, 100, '2025-01-10'),
(1, 'English',     'unit_test', 90, 100, '2025-01-10'),
(1, 'Telugu',      'unit_test', 88, 100, '2025-01-10'),
(1, 'Social',      'midterm',   72, 100, '2024-12-15');

-- Homework for STU001
INSERT INTO homework (student_id, subject, description, due_date, is_submitted) VALUES
(1, 'Mathematics', 'Complete exercises 5.1 to 5.5', '2025-01-20', 0),
(1, 'Science',     'Draw water cycle diagram',      '2025-01-18', 0),
(1, 'English',     'Write essay on My School',      '2025-01-17', 1);

-- Announcements
INSERT INTO announcements (school_id, title, message) VALUES
(1, 'Annual Day', 'Annual Day celebration on January 26th. All students must attend.'),
(1, 'Exam Schedule', 'Unit tests from February 1st to February 5th.'),
(1, 'Holiday Notice', 'School holiday on January 15th for Sankranti.');
