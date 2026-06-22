-- ============================================================
-- School Management System - Web App Database Setup
-- Run this after the existing schema and migration scripts
-- ============================================================

-- Messages table
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    subject VARCHAR(255) NOT NULL,
    message_body TEXT,
    message_type ENUM('Message', 'Announcement', 'Alert') DEFAULT 'Message',
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Message recipients
CREATE TABLE IF NOT EXISTS message_recipients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    message_id INT NOT NULL,
    recipient_id INT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP NULL,
    FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE,
    FOREIGN KEY (recipient_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Announcements
CREATE TABLE IF NOT EXISTS announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    category ENUM('General', 'Academic', 'Event', 'Urgent') DEFAULT 'General',
    priority ENUM('Low', 'Normal', 'High') DEFAULT 'Normal',
    posted_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (posted_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Applications table (if not exists)
CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    student_id VARCHAR(20),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_of_birth DATE,
    gender ENUM('Male', 'Female', 'Other'),
    email VARCHAR(150),
    phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    grade_level VARCHAR(50),
    previous_school VARCHAR(200),
    father_name VARCHAR(100),
    father_phone VARCHAR(20),
    mother_name VARCHAR(100),
    mother_phone VARCHAR(20),
    guardian_name VARCHAR(100),
    guardian_phone VARCHAR(20),
    status ENUM('Draft', 'Submitted', 'Approved', 'Rejected') DEFAULT 'Draft',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Ensure families table has all needed columns
ALTER TABLE families ADD COLUMN IF NOT EXISTS father_occupation VARCHAR(100);
ALTER TABLE families ADD COLUMN IF NOT EXISTS father_email VARCHAR(150);
ALTER TABLE families ADD COLUMN IF NOT EXISTS mother_occupation VARCHAR(100);
ALTER TABLE families ADD COLUMN IF NOT EXISTS mother_email VARCHAR(150);
ALTER TABLE families ADD COLUMN IF NOT EXISTS guardian_relation VARCHAR(50);
ALTER TABLE families ADD COLUMN IF NOT EXISTS guardian_email VARCHAR(150);
ALTER TABLE families ADD COLUMN IF NOT EXISTS city VARCHAR(100);
ALTER TABLE families ADD COLUMN IF NOT EXISTS state VARCHAR(100);
ALTER TABLE families ADD COLUMN IF NOT EXISTS postal_code VARCHAR(20);

-- Ensure users table has last_login
ALTER TABLE users ADD COLUMN IF NOT EXISTS last_login TIMESTAMP NULL;

-- Ensure student_registrations has all needed columns
ALTER TABLE student_registrations ADD COLUMN IF NOT EXISTS application_id INT NULL;
ALTER TABLE student_registrations ADD COLUMN IF NOT EXISTS registration_status VARCHAR(50) DEFAULT 'Pending';

-- Add some indexes for performance
CREATE INDEX IF NOT EXISTS idx_app_user ON applications(user_id);
CREATE INDEX IF NOT EXISTS idx_app_status ON applications(status);
CREATE INDEX IF NOT EXISTS idx_msg_sender ON messages(sender_id);
CREATE INDEX IF NOT EXISTS idx_ann_posted ON announcements(posted_by);
