-- Optional Lab5 demo cards for the two customers shipped with InitData.
INSERT INTO finance.bank_card (b_number, b_type, b_client_id, b_balance)
SELECT 'LAB5-DEMO-A', '储蓄卡', 1, 1000.00
WHERE EXISTS (SELECT 1 FROM finance.client WHERE c_id = 1)
  AND NOT EXISTS (SELECT 1 FROM finance.bank_card WHERE b_number = 'LAB5-DEMO-A');

INSERT INTO finance.bank_card (b_number, b_type, b_client_id, b_balance)
SELECT 'LAB5-DEMO-B', '储蓄卡', 2, 100.00
WHERE EXISTS (SELECT 1 FROM finance.client WHERE c_id = 2)
  AND NOT EXISTS (SELECT 1 FROM finance.bank_card WHERE b_number = 'LAB5-DEMO-B');
