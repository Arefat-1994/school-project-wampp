-- Comprehensively fix all missing tables for the course registration system

-- 1. Registration Settings (Missing in Admin)
CREATE TABLE IF NOT EXISTS registration_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    grade_level VARCHAR(50) NOT NULL UNIQUE,
    is_open BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by INT,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Ensure default settings exist for all grades
INSERT IGNORE INTO registration_settings (grade_level, is_open) VALUES
('O', TRUE), ('KG1', TRUE), ('KG2', TRUE), ('KG3', TRUE),
('1', TRUE), ('2', TRUE), ('3', TRUE), ('4', TRUE), ('5', TRUE),
('6', TRUE), ('7', TRUE), ('8', TRUE), ('9', TRUE), ('10', TRUE),
('11_natural', TRUE), ('12_natural', TRUE),
('11_social', TRUE), ('12_social', TRUE);

-- 2. Student Registrations (Ensure it exists)
CREATE TABLE IF NOT EXISTS student_registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    grade_level VARCHAR(50) NOT NULL,
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Registered', 'Dropped') DEFAULT 'Registered',
    UNIQUE KEY unique_student_registration (application_id, grade_level),
    FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
);

-- 3. Ensure Grade Tables Exist (Just in case)
CREATE TABLE IF NOT EXISTS kg_o (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS kg_1 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS kg_2 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS kg_3 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));

CREATE TABLE IF NOT EXISTS grade_1 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_2 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_3 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_4 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_5 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_6 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_7 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_8 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_9 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_10 (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));

CREATE TABLE IF NOT EXISTS grade_11_natural (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_12_natural (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_11_social (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
CREATE TABLE IF NOT EXISTS grade_12_social (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10));
