USE school;

-- Ensure students table has consistency with the reporting and registration logic
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    student_id VARCHAR(50) UNIQUE,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_of_birth DATE,
    gender VARCHAR(20),
    email VARCHAR(150),
    phone VARCHAR(20),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    profile_picture VARCHAR(500),
    admission_date DATE,
    current_year VARCHAR(20),
    current_semester VARCHAR(10),
    status VARCHAR(20) DEFAULT 'Active',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Fix potential missing columns in students table
ALTER TABLE students 
ADD COLUMN IF NOT EXISTS current_year VARCHAR(20),
ADD COLUMN IF NOT EXISTS current_semester VARCHAR(10);
