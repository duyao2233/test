-- Fix doctor triggers that force last_login_ip=NULL (hides login proof).
-- Run as a MySQL account with TRIGGER privilege (root@localhost often works; root@127.0.0.1 may not).
-- Review existing triggers first:
--   SHOW TRIGGERS FROM hys LIKE 'doctor';

-- Example: drop bad triggers (names vary by dump — adjust after SHOW TRIGGERS)
-- DROP TRIGGER IF EXISTS trg_doctor_login_clear_ip;
-- DROP TRIGGER IF EXISTS doctor_before_update;

-- Recreate a permissive BEFORE UPDATE that does NOT null last_login_ip.
-- Uncomment and rename after inspecting actual trigger bodies on the guest.

/*
DELIMITER //
CREATE TRIGGER doctor_bu_keep_ip
BEFORE UPDATE ON doctor
FOR EACH ROW
BEGIN
  -- intentionally do not set NEW.last_login_ip = NULL;
  IF NEW.last_login_time IS NULL AND OLD.last_login_time IS NOT NULL THEN
    SET NEW.last_login_time = OLD.last_login_time;
  END IF;
END//
DELIMITER ;
*/

SELECT 'Review SHOW TRIGGERS and edit this file before applying' AS msg;
