-- Final Comprehensive Database Fix
-- Based on User's Specific Attributes

USE school;

-- 1. Fix Registration Settings
ALTER TABLE registration_settings 
ADD COLUMN IF NOT EXISTS registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'CLOSED',
ADD COLUMN IF NOT EXISTS academic_year VARCHAR(20),
ADD COLUMN IF NOT EXISTS semester VARCHAR(10);

-- 2. Fix Applications
ALTER TABLE applications
ADD COLUMN IF NOT EXISTS academic_year VARCHAR(20);

-- 3. Rebuild/Fix Student Registrations
-- We use a robust approach to ensure all columns match user requirements
DROP TABLE IF EXISTS student_registrations;
CREATE TABLE student_registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    student_id INT NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender VARCHAR(10),
    grade_level VARCHAR(50),
    academic_year VARCHAR(20),
    semester VARCHAR(10),
    registration_status VARCHAR(20) DEFAULT 'Registered',
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
);

-- 4. Fix All Result Tables
DELIMITER //

CREATE PROCEDURE FixResultTables()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE tname VARCHAR(255);
    DECLARE cur CURSOR FOR 
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'school' AND table_name LIKE 'result_%';
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    OPEN cur;

    read_loop: LOOP
        FETCH cur INTO tname;
        IF done THEN
            LEAVE read_loop;
        END IF;

        -- Add/Update student_id
        SET @sql1 = CONCAT('ALTER TABLE ', tname, ' MODIFY COLUMN IF EXISTS student_id INT NOT NULL');
        -- If student_id doesn't exist, modify won't work, so we check first
        -- Since MySQL 8 doesn't have ADD COLUMN IF NOT EXISTS for all situations cleanly, we use a trick or just attempt it
        
        -- Better approach for student_id and semester
        SET @sql_check = CONCAT('SELECT count(*) INTO @col_exists FROM information_schema.columns WHERE table_schema="school" AND table_name="', tname, '" AND column_name="semester"');
        PREPARE stmt_check FROM @sql_check;
        EXECUTE stmt_check;
        DEALLOCATE PREPARE stmt_check;

        IF @col_exists = 0 THEN
            SET @sql_add = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN semester ENUM("I", "II") NOT NULL DEFAULT "I"');
            PREPARE stmt_add FROM @sql_add;
            EXECUTE stmt_add;
            DEALLOCATE PREPARE stmt_add;
        ELSE
            SET @sql_mod = CONCAT('ALTER TABLE ', tname, ' MODIFY COLUMN semester ENUM("I", "II") NOT NULL');
            PREPARE stmt_mod FROM @sql_mod;
            EXECUTE stmt_mod;
            DEALLOCATE PREPARE stmt_mod;
        END IF;

        SET @sql_check2 = CONCAT('SELECT count(*) INTO @col_exists2 FROM information_schema.columns WHERE table_schema="school" AND table_name="', tname, '" AND column_name="student_id"');
        PREPARE stmt_check2 FROM @sql_check2;
        EXECUTE stmt_check2;
        DEALLOCATE PREPARE stmt_check2;

        IF @col_exists2 = 0 THEN
            SET @sql_add2 = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN student_id INT NOT NULL');
            PREPARE stmt_add2 FROM @sql_add2;
            EXECUTE stmt_add2;
            DEALLOCATE PREPARE stmt_add2;
        ELSE
            SET @sql_mod2 = CONCAT('ALTER TABLE ', tname, ' MODIFY COLUMN student_id INT NOT NULL');
            PREPARE stmt_mod2 FROM @sql_mod2;
            EXECUTE stmt_mod2;
            DEALLOCATE PREPARE stmt_mod2;
        END IF;

    END LOOP;

    CLOSE cur;
END //

DELIMITER ;

CALL FixResultTables();
DROP PROCEDURE FixResultTables;
