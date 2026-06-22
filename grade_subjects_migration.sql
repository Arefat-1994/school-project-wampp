-- Migration file for Grade-Level Subjects and Registration System

-- =====================================================
-- 1. KINDERGARTEN LEVELS
-- =====================================================

-- KG-O (level = O)
CREATE TABLE IF NOT EXISTS kg_o (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO kg_o (subject_name, level) VALUES
('Amharic', 'O'),
('English', 'O'),
('Maths', 'O'),
('Oromifa', 'O'),
('Environmental Science', 'O'),
('Sport and Art', 'O')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- KG-1 (level = KG1)
CREATE TABLE IF NOT EXISTS kg_1 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO kg_1 (subject_name, level) VALUES
('Amharic', 'KG1'),
('English', 'KG1'),
('Maths', 'KG1'),
('Oromifa', 'KG1'),
('HPE', 'KG1')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- KG-2 (level = KG2)
CREATE TABLE IF NOT EXISTS kg_2 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO kg_2 (subject_name, level) VALUES
('Amharic', 'KG2'),
('English', 'KG2'),
('Maths', 'KG2'),
('Oromifa', 'KG2'),
('Environmental Science', 'KG2'),
('Sport and Art', 'KG2')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- KG-3 (level = KG3)
CREATE TABLE IF NOT EXISTS kg_3 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO kg_3 (subject_name, level) VALUES
('Amharic', 'KG3'),
('English', 'KG3'),
('Maths', 'KG3'),
('Oromifa', 'KG3'),
('Environmental Science', 'KG3'),
('HPE', 'KG3'),
('Art', 'KG3')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- =====================================================
-- 2. PRIMARY SCHOOL
-- =====================================================

-- Grade 1 (level = 1)
CREATE TABLE IF NOT EXISTS grade_1 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_1 (subject_name, level) VALUES
('Amharic', '1'),
('Oromifa', '1'),
('Maths', '1'),
('English', '1'),
('Environmental Science', '1'),
('HPE', '1')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 2 (level = 2)
CREATE TABLE IF NOT EXISTS grade_2 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_2 (subject_name, level) VALUES
('Amharic', '2'),
('Oromifa', '2'),
('Maths', '2'),
('English', '2'),
('Environmental Science', '2'),
('HPE', '2')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 3 (level = 3)
CREATE TABLE IF NOT EXISTS grade_3 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_3 (subject_name, level) VALUES
('Amharic', '3'),
('Oromifa', '3'),
('Maths', '3'),
('English', '3'),
('Environmental Science', '3'),
('HPE', '3')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 4 (level = 4)
CREATE TABLE IF NOT EXISTS grade_4 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_4 (subject_name, level) VALUES
('Amharic', '4'),
('Oromifa', '4'),
('Maths', '4'),
('English', '4'),
('Environmental Science', '4'),
('HPE', '4')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 5
CREATE TABLE IF NOT EXISTS grade_5 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_5 (subject_name, level) VALUES
('Amharic', '5'),
('Oromifa', '5'),
('English', '5'),
('Maths', '5'),
('Environmental Science', '5'),
('HPE', '5'),
('Art', '5'),
('Moral', '5'),
('Social Science', '5')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 6
CREATE TABLE IF NOT EXISTS grade_6 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_6 (subject_name, level) VALUES
('Amharic', '6'),
('Oromifa', '6'),
('English', '6'),
('Maths', '6'),
('Environmental Science', '6'),
('HPE', '6'),
('Art', '6'),
('Moral', '6'),
('Social Science', '6')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 7
CREATE TABLE IF NOT EXISTS grade_7 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_7 (subject_name, level) VALUES
('Amharic', '7'),
('Oromifa', '7'),
('English', '7'),
('Maths', '7'),
('General Science', '7'),
('HPE', '7'),
('Art', '7'),
('Citizenship Education', '7'),
('Social Studies', '7'),
('IT', '7'),
('Career', '7')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 8
CREATE TABLE IF NOT EXISTS grade_8 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_8 (subject_name, level) VALUES
('Amharic', '8'),
('Oromifa', '8'),
('English', '8'),
('Maths', '8'),
('General Science', '8'),
('HPE', '8'),
('Art', '8'),
('Citizenship Education', '8'),
('Social Studies', '8'),
('IT', '8'),
('Career', '8')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- =====================================================
-- 3. SECONDARY SCHOOL
-- =====================================================

-- Grade 9
CREATE TABLE IF NOT EXISTS grade_9 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_9 (subject_name, level) VALUES
('Amharic', '9'),
('Oromifa', '9'),
('English', '9'),
('Maths', '9'),
('Physics', '9'),
('Chemistry', '9'),
('Biology', '9'),
('Geography', '9'),
('History', '9'),
('Civics', '9'),
('Economics', '9'),
('HPE', '9'),
('IT', '9')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 10
CREATE TABLE IF NOT EXISTS grade_10 (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_10 (subject_name, level) VALUES
('Amharic', '10'),
('Oromifa', '10'),
('English', '10'),
('Maths', '10'),
('Physics', '10'),
('Chemistry', '10'),
('Biology', '10'),
('Geography', '10'),
('History', '10'),
('Civics', '10'),
('Economics', '10'),
('HPE', '10'),
('IT', '10')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- =====================================================
-- 4. PREPARATORY
-- =====================================================

-- Grade 11 – Natural Stream
CREATE TABLE IF NOT EXISTS grade_11_natural (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_11_natural (subject_name, level) VALUES
('Amharic', '11'),
('Oromifa', '11'),
('English', '11'),
('Maths', '11'),
('Physics', '11'),
('Chemistry', '11'),
('Biology', '11'),
('Agriculture', '11'),
('IT', '11')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 12 – Natural Stream
CREATE TABLE IF NOT EXISTS grade_12_natural (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_12_natural (subject_name, level) VALUES
('Amharic', '12'),
('Oromifa', '12'),
('English', '12'),
('Maths', '12'),
('Physics', '12'),
('Chemistry', '12'),
('Biology', '12'),
('Agriculture', '12'),
('IT', '12')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 11 – Social Stream
CREATE TABLE IF NOT EXISTS grade_11_social (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_11_social (subject_name, level) VALUES
('Amharic', '11'),
('Oromifa', '11'),
('English', '11'),
('Maths', '11'),
('Geography', '11'),
('History', '11'),
('Economics', '11'),
('IT', '11')
ON DUPLICATE KEY UPDATE subject_name=subject_name;

-- Grade 12 – Social Stream
CREATE TABLE IF NOT EXISTS grade_12_social (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100),
    level VARCHAR(10)
);

INSERT INTO grade_12_social (subject_name, level) VALUES
('Amharic', '12'),
('Oromifa', '12'),
('English', '12'),
('Maths', '12'),
('Geography', '12'),
('History', '12'),
('Economics', '12'),
('IT', '12')
ON DUPLICATE KEY UPDATE subject_name=subject_name;


-- =====================================================
-- 5. REGISTRATION TRACKING TABLES
-- =====================================================

-- Table to track if a student has registered for a grade level
CREATE TABLE IF NOT EXISTS student_registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    grade_level VARCHAR(50) NOT NULL,
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Registered', 'Dropped') DEFAULT 'Registered',
    UNIQUE KEY unique_student_registration (application_id, grade_level),
    FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
);

-- Table to control if registration is open for a specific grade
CREATE TABLE IF NOT EXISTS registration_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    grade_level VARCHAR(50) NOT NULL UNIQUE,
    is_open BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by INT,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Initialize settings for all grades
INSERT IGNORE INTO registration_settings (grade_level, is_open) VALUES
('O', TRUE), ('KG1', TRUE), ('KG2', TRUE), ('KG3', TRUE),
('1', TRUE), ('2', TRUE), ('3', TRUE), ('4', TRUE), ('5', TRUE),
('6', TRUE), ('7', TRUE), ('8', TRUE), ('9', TRUE), ('10', TRUE),
('11_natural', TRUE), ('12_natural', TRUE),
('11_social', TRUE), ('12_social', TRUE);
