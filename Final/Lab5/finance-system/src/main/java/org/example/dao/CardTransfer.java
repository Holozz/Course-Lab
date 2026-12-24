package org.example.dao;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class CardTransfer {
    private final Connection conn;

    public CardTransfer(Connection conn) {
        this.conn = conn;
    }

    public long insert(String fromCard, String toCard, BigDecimal amount) throws SQLException {
        String sql = """
                INSERT INTO finance.card_transfer (from_card_number, to_card_number, amount)
                VALUES (?, ?, ?)
                RETURNING transfer_id
                """;
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, fromCard);
            stmt.setString(2, toCard);
            stmt.setBigDecimal(3, amount);
            try (ResultSet rs = stmt.executeQuery()) {
                rs.next();
                return rs.getLong(1);
            }
        }
    }
}
