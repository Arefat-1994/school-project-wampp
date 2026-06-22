USE school;

DELIMITER //

CREATE PROCEDURE FixResultTablesStrict()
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

        -- 1. Ensure columns exist and match types
        
        -- student_id INT NOT NULL
        SET @sql = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN IF NOT EXISTS student_id INT NOT NULL');
        PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

        -- semester ENUM / VARCHAR
        SET @sql = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN IF NOT EXISTS semester VARCHAR(10) NOT NULL DEFAULT "I"');
        PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

        -- academic_year VARCHAR
        SET @sql = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN IF NOT EXISTS academic_year VARCHAR(20)');
        PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

        -- result_date TIMESTAMP/DATETIME
        SET @sql = CONCAT('ALTER TABLE ', tname, ' ADD COLUMN IF NOT EXISTS result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP');
        PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

        -- result_id (Ensure Primary Key is consistent, usually id or result_id)
        -- If user specifically wants 'result_id', we might need to rename 'id' if it exists, or just ensure an ID exists.
        -- Assuming 'id' is the PK currently. Let's add 'result_id' if strictly needed or treat 'id' as 'result_id'.
        -- For now, we will assume 'id' is standard, but user asked for 'result_id'. 
        -- Let's check if 'result_id' exists, if not, change 'id' to 'result_id' if 'id' exists.
        
        SET @exists_id = 0;
        SELECT count(*) INTO @exists_id FROM information_schema.columns WHERE table_schema='school' AND table_name=tname AND column_name='id';
        
        SET @exists_res_id = 0;
        SELECT count(*) INTO @exists_res_id FROM information_schema.columns WHERE table_schema='school' AND table_name=tname AND column_name='result_id';
        
        IF @exists_id > 0 AND @exists_res_id = 0 THEN
             SET @sql = CONCAT('ALTER TABLE ', tname, ' CHANGE COLUMN id result_id INT AUTO_INCREMENT');
             PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
        END IF;

    END LOOP;

    CLOSE cur;
END //

DELIMITER ;

CALL FixResultTablesStrict();
DROP PROCEDURE FixResultTablesStrict;
