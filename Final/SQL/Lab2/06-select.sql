-- 来源：《GaussDB案例》2.5.2、截图 180528 至 180638。
\set ON_ERROR_STOP on

SELECT * FROM bank_card;
SELECT b_number, b_type FROM bank_card;
SELECT a.c_id, a.c_name, a.c_mail, b.b_number
FROM client a, bank_card b WHERE a.c_id = 1 AND b.b_c_id = 1;
SELECT b_c_id AS CardID, b_type AS CardType FROM bank_card;
SELECT a.c_id AS CID, a.c_name AS Name, a.c_mail AS Email, b.b_number AS CardNumber
FROM client a, bank_card b WHERE a.c_id = 1 AND b.b_c_id = 1;

SELECT * FROM bank_card WHERE b_type = 'Credit Card';
SELECT * FROM bank_card WHERE b_c_id = 1 AND b_type = 'Credit Card';

SELECT c.c_id, b.b_number, b.b_type
FROM client c JOIN bank_card b ON b.b_c_id = c.c_id;
SELECT c.c_id, c.c_name, b.b_number, b.b_type
FROM client c LEFT JOIN bank_card b ON b.b_c_id = c.c_id;
SELECT c.c_id, c.c_name, b.b_number, b.b_type
FROM client c RIGHT JOIN bank_card b ON b.b_c_id = c.c_id;
SELECT c.c_id, c.c_name, b.b_number, b.b_type
FROM client c FULL JOIN bank_card b ON b.b_c_id = c.c_id;

SELECT i_name, i_amount, i_person FROM insurance WHERE i_id > 2 ORDER BY i_amount DESC;
SELECT i_name, i_id, i_amount, i_person FROM insurance LIMIT 2 OFFSET 1;
