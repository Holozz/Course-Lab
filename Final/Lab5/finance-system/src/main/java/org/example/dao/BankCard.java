package org.example.dao;

import javax.sql.rowset.CachedRowSet;
import javax.sql.rowset.RowSetProvider;
import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class BankCard {
    public BigDecimal lockBalance(String cardNumber) throws SQLException {
        String sql = "SELECT b_balance FROM finance.bank_card WHERE b_number = ? FOR UPDATE";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, cardNumber);
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? rs.getBigDecimal(1) : null;
            }
        }
    }

    public void updateBalance(String cardNumber, BigDecimal balance) throws SQLException {
        String sql = "UPDATE finance.bank_card SET b_balance = ? WHERE b_number = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setBigDecimal(1, balance);
            stmt.setString(2, cardNumber);
            if (stmt.executeUpdate() != 1) {
                throw new SQLException("未能更新银行卡余额。");
            }
        }
    }

    private static final String SELECT_CARD = """
            SELECT b_number AS "银行卡号", b_type AS "卡片类型", b_client_id AS "客户ID"
            FROM finance.bank_card
            """;

    private final Connection conn;

    public BankCard(Connection conn) {
        this.conn = conn;
    }

    public ResultSet queryBankCardList() throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_CARD + " ORDER BY b_number")) {
            return readCards(stmt);
        }
    }
    // 根据卡号查询银行卡
    public ResultSet queryBankCardByCardNumber(String cardNumber) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_CARD + " WHERE b_number = ?")) {
            stmt.setString(1, cardNumber);
            return readCards(stmt);
        }
    }
    // 根据客户编号查询银行卡
    // 同一客户可以持有多张卡，按卡号排序便于展示。
    public ResultSet queryBankCardByClientId(int clientId) throws SQLException {
        String sql = SELECT_CARD + " WHERE b_client_id = ? ORDER BY b_number";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, clientId);
            return readCards(stmt);
        }
    }

    private ResultSet readCards(PreparedStatement stmt) throws SQLException {
        CachedRowSet rows = RowSetProvider.newFactory().createCachedRowSet();
        try (ResultSet rs = stmt.executeQuery()) {
            rows.populate(rs);
        }
        return rows;
    }
    // 统计客户持卡数量（后续业务可能需要判断）
    public int countOfBankCards(int clientId) throws SQLException {
        String sql = "SELECT COUNT(*) FROM finance.bank_card WHERE b_client_id = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, clientId);
            try (ResultSet rs = stmt.executeQuery()) {
                rs.next();
                return rs.getInt(1);
            }
        }
    }
    // 开卡
    public boolean insertBankCard(String cardNumber, String cardType, int clientId) throws SQLException {
        String sql = "INSERT INTO finance.bank_card (b_number, b_type, b_client_id) VALUES (?, ?, ?)";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, cardNumber);
            stmt.setString(2, cardType);
            stmt.setInt(3, clientId);
            return stmt.executeUpdate() == 1;
        }
    }
    //销卡
    public boolean deleteBankCardByCardNumber(String cardNumber) throws SQLException {
        String sql = "DELETE FROM finance.bank_card WHERE b_number = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, cardNumber);
            return stmt.executeUpdate() == 1;
        }
    }
}
