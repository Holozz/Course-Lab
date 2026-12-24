CREATE INDEX IF NOT EXISTS idx_asset_client_id_asset_id
ON finance.financial_asset (a_client_id, a_id);

ANALYZE finance.financial_asset;
