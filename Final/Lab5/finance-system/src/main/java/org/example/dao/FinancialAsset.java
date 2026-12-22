package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class FinancialAsset {
    private static final String SELECT_ASSET = """
            SELECT a_id AS "资产编号", a_client_id AS "客户ID", a_product_id AS "产品编号",
                   a_type AS "产品类型", a_status AS "状态", a_quantity AS "金额",
                   a_income AS "收益金额", a_purchase_time AS "申购时间"
            FROM finance.financial_asset
            """;

    private final Connection conn;

    public FinancialAsset(Connection conn) {
        this.conn = conn;
    }

    public ResultSet queryAssetList() throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_ASSET + " ORDER BY a_id")) {
            return DBUtil.readRows(stmt);
        }
    }

    public ResultSet queryAssetById(int assetId) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_ASSET + " WHERE a_id = ?")) {
            stmt.setInt(1, assetId);
            return DBUtil.readRows(stmt);
        }
    }

    public ResultSet queryAssetByClientId(int clientId) throws SQLException {
        String sql = SELECT_ASSET + " WHERE a_client_id = ? ORDER BY a_id";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, clientId);
            return DBUtil.readRows(stmt);
        }
    }

    // 按指导书，a_quantity 存放申购金额，新资产的收益从 0 开始。
    public boolean insertAssetRecord(int assetId, int clientId, int productId, int assetType, int quantity)
            throws SQLException {
        String sql = """
                INSERT INTO finance.financial_asset
                    (a_id, a_client_id, a_product_id, a_type, a_status, a_quantity, a_income, a_purchase_time)
                VALUES (?, ?, ?, ?, '可用', ?, 0, CURRENT_DATE)
                """;
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, assetId);
            stmt.setInt(2, clientId);
            stmt.setInt(3, productId);
            stmt.setInt(4, assetType);
            stmt.setInt(5, quantity);
            return stmt.executeUpdate() == 1;
        }
    }
    // 赎回理财产品
    public boolean deleteAssetRecordById(int assetId) throws SQLException {
        String sql = "DELETE FROM finance.financial_asset WHERE a_id = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, assetId);
            return stmt.executeUpdate() == 1;
        }
    }
    // 统计财产数量
    public int countOfAssetRecords(int clientId) throws SQLException {
        String sql = "SELECT COUNT(*) FROM finance.financial_asset WHERE a_client_id = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, clientId);
            try (ResultSet rs = stmt.executeQuery()) {
                rs.next();
                return rs.getInt(1);
            }
        }
    }
}
