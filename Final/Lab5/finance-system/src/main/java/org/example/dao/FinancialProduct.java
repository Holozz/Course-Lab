package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class FinancialProduct {
    private static final String SELECT_PRODUCT = """
            SELECT p_id AS "产品编号", p_name AS "产品名称", p_description AS "产品描述",
                   p_amount AS "购买金额", p_year AS "理财年限"
            FROM finance.financial_product
            """;

    private final Connection conn;

    public FinancialProduct(Connection conn) {
        this.conn = conn;
    }
    // 查询产品
    public ResultSet queryProductList() throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_PRODUCT + " ORDER BY p_id")) {
            return DBUtil.readRows(stmt);
        }
    }

    public ResultSet queryProductById(int productId) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_PRODUCT + " WHERE p_id = ?")) {
            stmt.setInt(1, productId);
            return DBUtil.readRows(stmt);
        }
    }
}
