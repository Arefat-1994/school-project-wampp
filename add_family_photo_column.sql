-- =====================================================
-- SQL Script: Add photo_path column to families table
-- Run this script in your MySQL database to add the 
-- photo upload functionality column
-- =====================================================

-- Add photo_path column to families table if it doesn't exist
ALTER TABLE families 
ADD COLUMN IF NOT EXISTS photo_path VARCHAR(500) NULL AFTER emergency_contact;

-- Alternative syntax if your MySQL version doesn't support IF NOT EXISTS:
-- First check if column exists, if running manually:
-- SHOW COLUMNS FROM families LIKE 'photo_path';
-- If not exists, run:
-- ALTER TABLE families ADD COLUMN photo_path VARCHAR(500) NULL;

-- Verify the column was added
-- SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
-- WHERE TABLE_NAME = 'families' AND COLUMN_NAME = 'photo_path';

-- =====================================================
-- Full CREATE TABLE statement for reference (if needed)
-- =====================================================
/*
CREATE TABLE IF NOT EXISTS families (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    family_id VARCHAR(50) UNIQUE,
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
*/
