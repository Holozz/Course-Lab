-- 数据库 finance；截图迁移后由 vladi 查询。迁移文件本身在 ../project。
\set ON_ERROR_STOP on
SELECT current_user, current_database(), COUNT(*) AS cards,
       SUM(b_balance) AS total_balance
FROM finance.bank_card;
\d finance.card_transfer
-- 复核点来自恢复库迁移试跑的原查询
SELECT pg_get_constraintdef(oid) AS constraint_definition
FROM pg_constraint
WHERE conname IN ('bank_card_balance_nonnegative',
                  'card_transfer_amount_positive', 'card_transfer_distinct_cards')
ORDER BY conname;
-- 恢复库试跑中使用的写入探针（在已迁移的隔离恢复库中单独执行）
-- BEGIN;
-- INSERT INTO finance.card_transfer (from_card_number, to_card_number, amount)
-- VALUES ('lab5_probe_a', 'lab5_probe_b', 1.25) RETURNING transfer_id, amount;
-- ROLLBACK;
