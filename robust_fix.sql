USE school;

-- Fix registration_settings
-- We ensure it has all columns and grade_level is optional or has a default
ALTER TABLE registration_settings 
MODIFY COLUMN grade_level VARCHAR(50) NULL;

-- Try adding columns individually (ignoring errors if they already exist)
-- This is safer for older MySQL versions
DROP PROCEDURE IF EXISTS AddColumnSafely;
DELIMITER //
CREATE PROCEDURE AddColumnSafely(
    IN tableName VARCHAR(255),
    IN columnName VARCHAR(255),
    IN columnDefinition VARCHAR(255)
)
BEGIN
    IF NOT EXISTS (
        SELECT * FROM information_schema.columns 
        WHERE table_schema = DATABASE() 
        AND table_name = tableName 
        AND column_name = columnName
    ) THEN
        SET @sql = CONCAT('ALTER TABLE ', tableName, ' ADD COLUMN ', columnName, ' ', columnDefinition);
        PREPARE stmt FROM @sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END //
DELIMITER ;

-- Fix registration_settings
CALL AddColumnSafely('registration_settings', 'registration_status', 'ENUM("OPEN", "CLOSED") DEFAULT "CLOSED"');
CALL AddColumnSafely('registration_settings', 'academic_year', 'VARCHAR(20)');
CALL AddColumnSafely('registration_settings', 'semester', 'VARCHAR(10)');

-- Fix applications
CALL AddColumnSafely('applications', 'academic_year', 'VARCHAR(20)');

-- Fix all result_ tables
DELIMITER //
CREATE PROCEDURE FixAllResultTables()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE tname VARCHAR(255);
    DECLARE cur CURSOR FOR 
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = DATABASE() AND table_name LIKE 'result_%';
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    OPEN cur;
    read_loop: LOOP
        FETCH cur INTO tname;
        IF done THEN LEAVE read_loop; END IF;
        
        -- Add semester if missing
        IF NOT EXISTS (
            SELECT * FROM information_schema.columns 
            WHERE table_schema = DATABASE() AND table_name = tname AND column_name = 'semester'
        ) THEN
            SET @sql1 = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN semester ENUM("I", "II") NOT NULL DEFAULT "I"');
            PREPARE stmt1 FROM @sql1; EXECUTE stmt1; DEALLOCATE PREPARE stmt1;
        ELSE
            -- Ensure it is the correct type
            SET @sql1 = CONCAT('ALTER TABLE ', tname, ' MODIFY COLUMN semester ENUM("I", "II") NOT NULL');
            PREPARE stmt1 FROM @sql1; EXECUTE stmt1; DEALLOCATE PREPARE stmt1;
        END IF;

        -- Add student_id if missing
        IF NOT EXISTS (
            SELECT * FROM information_schema.columns 
            WHERE table_schema = DATABASE() AND table_name = tname AND column_name = 'student_id'
        ) THEN
            SET @sql2 = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN student_id INT NOT NULL');
            PREPARE stmt2 FROM @sql2; EXECUTE stmt2; DEALLOCATE PREPARE stmt2;
        ELSE
            SET @sql2 = CONCAT('ALTER TABLE ', tname, ' MODIFY COLUMN student_id INT NOT NULL');
            PREPARE stmt2 FROM @sql2; EXECUTE stmt2; DEALLOCATE PREPARE stmt2;
        END IF;
    END LOOP;
    CLOSE cur;
END //
DELIMITER ;

CALL FixAllResultTables();

DROP PROCEDURE IF EXISTS AddColumnSafely;
DROP PROCEDURE IF EXISTS FixAllResultTables;
