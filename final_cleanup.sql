USE school;

-- 1. Unify Teacher Data
-- We use teacher_assignments as the single source
DROP TABLE IF EXISTS teacher_courses; -- Old table name causing confusion

CREATE TABLE IF NOT EXISTS teacher_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    teacher_id INT NOT NULL,
    grade_level VARCHAR(50) NOT NULL,
    subject_name VARCHAR(100) NOT NULL,
    academic_year VARCHAR(20),
    semester VARCHAR(10) DEFAULT '1', -- added missing column
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE,
    UNIQUE KEY unique_assignment (teacher_id, grade_level, subject_name, academic_year, semester)
);

-- 2. Fix registration_settings (Make it global per year/sem)
DROP TABLE IF EXISTS registration_settings;
CREATE TABLE registration_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    academic_year VARCHAR(20) NOT NULL,
    semester VARCHAR(10) NOT NULL,
    registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'CLOSED',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_setting (academic_year, semester)
);

-- Initialize global settings for current year if not exists
INSERT IGNORE INTO registration_settings (academic_year, semester, registration_status) 
VALUES ('2025/2026', '1', 'OPEN'), ('2025/2026', '2', 'CLOSED');

-- 3. Ensure results tables have semester and student_id
-- We'll also do this via Python to be extra safe, but putting a few common ones here
ALTER TABLE result_grade_1 ADD COLUMN IF NOT EXISTS semester ENUM('I', 'II') NOT NULL DEFAULT 'I', ADD COLUMN IF NOT EXISTS student_id INT NOT NULL;
ALTER TABLE result_grade_7 ADD COLUMN IF NOT EXISTS semester ENUM('I', 'II') NOT NULL DEFAULT 'I', ADD COLUMN IF NOT EXISTS student_id INT NOT NULL;
