-- Apply once after InitTable in one transaction, as the owner of the finance schema and tables.
ALTER TABLE finance.bank_card
    ADD COLUMN b_balance NUMERIC(18, 2) NOT NULL DEFAULT 0
        CONSTRAINT bank_card_balance_nonnegative CHECK (b_balance >= 0);

-- Keep card numbers as historical snapshots so closing a card preserves its transfers.
CREATE TABLE finance.card_transfer (
    transfer_id BIGSERIAL PRIMARY KEY,
    from_card_number CHAR(30) NOT NULL,
    to_card_number CHAR(30) NOT NULL,
    amount NUMERIC(18, 2) NOT NULL,
    transferred_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT card_transfer_amount_positive CHECK (amount > 0),
    CONSTRAINT card_transfer_distinct_cards CHECK (from_card_number <> to_card_number)
);
