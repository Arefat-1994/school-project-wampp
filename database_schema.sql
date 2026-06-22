-- =====================================================
-- School Management System - Redesigned Database Schema
-- =====================================================

-- Create and select database
CREATE DATABASE IF NOT EXISTS school CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE school;

-- =====================================================
-- 1. USERS TABLE (Authentication)
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL, -- Stored as SHA256 with pepper
    role ENUM('admin', 'student', 'teacher', 'family') NOT NULL DEFAULT 'student',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- =====================================================
-- 2. TEACHERS TABLE
-- =====================================================
-- Contains core profile information
CREATE TABLE IF NOT EXISTS teachers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    teacher_id VARCHAR(50) UNIQUE NOT NULL, -- e.g., TCH20260001
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender ENUM('Male', 'Female', 'Other') DEFAULT 'Male',
    email VARCHAR(150) NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(100), -- "Role"
    hire_date DATE,
    certificate_path VARCHAR(500), -- Uploaded file path
    profile_picture VARCHAR(500), -- Uploaded photo path
    status ENUM('Active', 'Inactive', 'On Leave') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_teacher_id (teacher_id),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- =====================================================
-- 3. TEACHER ASSIGNMENTS TABLE (Multi-Subject Support)
-- =====================================================
-- Handles the many-to-many relationship between teachers and their assigned subjects/grades
CREATE TABLE IF NOT EXISTS teacher_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    teacher_id INT NOT NULL,
    grade_level VARCHAR(50) NOT NULL, -- e.g., "Grade 1", "KG 2"
    subject_name VARCHAR(100) NOT NULL,
    academic_year VARCHAR(20), -- e.g., "2025/2026"
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE,
    UNIQUE KEY unique_teacher_assignment (teacher_id, grade_level, subject_name, academic_year),
    INDEX idx_teacher (teacher_id),
    INDEX idx_grade_subject (grade_level, subject_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- =====================================================
-- 4. FAMILIES TABLE
-- =====================================================
CREATE TABLE IF NOT EXISTS families (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    family_id VARCHAR(50) UNIQUE, -- e.g., FAM20260001
    father_name VARCHAR(100),
    father_occupation VARCHAR(100),
    father_phone VARCHAR(20),
    father_email VARCHAR(150),
    mother_name VARCHAR(100),
    mother_occupation VARCHAR(100),
    mother_phone VARCHAR(20),
    mother_email VARCHAR(150),
    guardian_name VARCHAR(100),
    guardian_relation VARCHAR(50),
    guardian_phone VARCHAR(20),
    guardian_email VARCHAR(150),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    emergency_contact VARCHAR(255),
    photo_path VARCHAR(500),
    locked_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_family_id (family_id),
    INDEX idx_father_phone (father_phone),
    INDEX idx_mother_phone (mother_phone),
    INDEX idx_guardian_phone (guardian_phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- =====================================================
-- 5. INITIAL DATA
-- =====================================================

-- Default Admin (Password: admin1234)
-- Note: The application uses salt/pepper for hashing. 
-- This is the SHA256('admin1234' + 'sms_secret_pepper_2026')
INSERT INTO users (username, password, role) VALUES 
('admin', '0ccf58f7129f10a0e53b47f07851216a90899bb186084478f711d95738870197', 'admin')
ON DUPLICATE KEY UPDATE username=username;
