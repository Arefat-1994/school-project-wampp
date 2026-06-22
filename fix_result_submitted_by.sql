
DELIMITER //

CREATE PROCEDURE AddInsertedByColumn()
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
        IF done THEN
            LEAVE read_loop;
        END IF;

        SET @s = CONCAT('ALTER TABLE `', tname, '` ADD COLUMN IF NOT EXISTS `inserted_by` VARCHAR(100) DEFAULT "Unknown"');
        PREPARE stmt FROM @s;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
    END LOOP;

    CLOSE cur;
END //

DELIMITER ;

CALL AddInsertedByColumn();
DROP PROCEDURE AddInsertedByColumn;
