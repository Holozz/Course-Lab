-- 来源：TransferServiceCheck.java、BankCard.java、CardTransfer.java。
-- 归档其中实际使用的参数化 SQL。JDBC 的 ? 改写为 PREPARE 的 $1、$2 等。
-- 运行本文件仅创建该会话的 prepared statements，不执行转账或写入。
-- 原回归测试仍由 TransferServiceCheck 驱动，负责绑定卡号、构造溢出与断言回滚。
\set ON_ERROR_STOP on
PREPARE lab5_probe_insert_card (bpchar, numeric) AS
    INSERT INTO finance.bank_card (b_number, b_type, b_client_id, b_balance)
    VALUES ($1, '储蓄卡', 1, $2);

PREPARE lab5_probe_read_balance (bpchar) AS
    SELECT b_balance FROM finance.bank_card WHERE b_number = $1;

PREPARE lab5_probe_lock_card (bpchar) AS
    SELECT b_balance FROM finance.bank_card WHERE b_number = $1 FOR UPDATE;

PREPARE lab5_probe_update_balance (numeric, bpchar) AS
    UPDATE finance.bank_card SET b_balance = $1 WHERE b_number = $2;

PREPARE lab5_probe_write_ledger (bpchar, bpchar, numeric) AS
    INSERT INTO finance.card_transfer (from_card_number, to_card_number, amount)
    VALUES ($1, $2, $3) RETURNING transfer_id;

PREPARE lab5_probe_read_ledger (bigint) AS
    SELECT amount FROM finance.card_transfer WHERE transfer_id = $1;

PREPARE lab5_probe_count_transfers (bpchar) AS
    SELECT COUNT(*) FROM finance.card_transfer WHERE from_card_number = $1;
