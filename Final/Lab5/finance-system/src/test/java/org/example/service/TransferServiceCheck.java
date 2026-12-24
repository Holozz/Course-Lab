package org.example.service;

import org.example.util.DBUtil;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.UUID;

public class TransferServiceCheck {
    public static void main(String[] args) throws SQLException {
        String prefix = "lab5_" + UUID.randomUUID().toString().substring(0, 12);
        String payer = prefix + "_a";
        String recipient = prefix + "_b";
        String fullCard = prefix + "_c";
        BigDecimal max = new BigDecimal("9999999999999999.99");
        try (Connection conn = DBUtil.getConnection()) {
            conn.setAutoCommit(false);
            try {
                insertCard(conn, payer, new BigDecimal("100.00"));
                insertCard(conn, recipient, new BigDecimal("20.00"));
                insertCard(conn, fullCard, max);
                Service service = new Service(conn);

                Service.TransferReceipt receipt = service.transfer(payer, recipient, new BigDecimal("30.25"));
                BigDecimal payerAfter = balance(conn, payer);
                BigDecimal recipientAfter = balance(conn, recipient);
                BigDecimal ledgerAmount = ledgerAmount(conn, receipt.transferId());
                check(payerAfter.compareTo(new BigDecimal("69.75")) == 0
                        && recipientAfter.compareTo(new BigDecimal("50.25")) == 0
                        && ledgerAmount.compareTo(new BigDecimal("30.25")) == 0
                        && countTransfers(conn, payer) == 1, "正常转账结果错误");
                System.out.printf("正常转账通过：付款卡 100.00 → %s，收款卡 20.00 → %s，流水金额 %s。%n",
                        payerAfter, recipientAfter, ledgerAmount);

                try {
                    service.transfer(payer, recipient, new BigDecimal("70.00"));
                    throw new AssertionError("余额不足时仍然转账");
                } catch (IllegalArgumentException e) {
                    check(e.getMessage().contains("余额不足"), "业务拒绝原因不符");
                }
                BigDecimal payerRejected = balance(conn, payer);
                BigDecimal recipientRejected = balance(conn, recipient);
                int countRejected = countTransfers(conn, payer);
                check(payerRejected.compareTo(payerAfter) == 0 && recipientRejected.compareTo(recipientAfter) == 0
                        && countRejected == 1, "余额不足时数据被修改");
                System.out.printf("余额不足通过：付款卡 %s，收款卡 %s，流水仍为 %d 条。%n",
                        payerRejected, recipientRejected, countRejected);

                try {
                    service.transfer(payer, fullCard, BigDecimal.ONE);
                    throw new AssertionError("超出收款卡余额精度时仍然转账");
                } catch (SQLException e) {
                    check("22003".equals(e.getSQLState()), "预期入账金额溢出，实际 SQLSTATE 为 " + e.getSQLState());
                }
                BigDecimal payerRolledBack = balance(conn, payer);
                BigDecimal fullCardAfter = balance(conn, fullCard);
                int countRolledBack = countTransfers(conn, payer);
                check(payerRolledBack.compareTo(payerAfter) == 0 && fullCardAfter.compareTo(max) == 0
                        && countRolledBack == 1, "入账异常后数据没有回滚");
                System.out.printf("入账异常回滚通过：付款卡恢复为 %s，满额收款卡保持 %s，流水仍为 %d 条。%n",
                        payerRolledBack, fullCardAfter, countRolledBack);

                try {
                    service.closeCard(payer);
                    throw new AssertionError("有余额的卡可被注销");
                } catch (IllegalArgumentException e) {
                    check(e.getMessage().contains("余额未清零"), "销卡拒绝原因不符");
                }
                System.out.println("销卡校验通过：银行卡余额未清零时禁止销卡。");
            } finally {
                conn.rollback();
            }
            System.out.println("测试事务已回滚，实验卡和流水均未保留。");
        }
    }

    private static void insertCard(Connection conn, String number, BigDecimal balance) throws SQLException {
        String sql = """
                INSERT INTO finance.bank_card (b_number, b_type, b_client_id, b_balance)
                VALUES (?, '储蓄卡', 1, ?)
                """;
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, number);
            stmt.setBigDecimal(2, balance);
            stmt.executeUpdate();
        }
    }

    private static BigDecimal balance(Connection conn, String number) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(
                "SELECT b_balance FROM finance.bank_card WHERE b_number = ?")) {
            stmt.setString(1, number);
            try (ResultSet rs = stmt.executeQuery()) {
                check(rs.next(), "测试卡不存在");
                return rs.getBigDecimal(1);
            }
        }
    }

    private static BigDecimal ledgerAmount(Connection conn, long id) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(
                "SELECT amount FROM finance.card_transfer WHERE transfer_id = ?")) {
            stmt.setLong(1, id);
            try (ResultSet rs = stmt.executeQuery()) {
                check(rs.next(), "未生成转账流水");
                return rs.getBigDecimal(1);
            }
        }
    }

    private static int countTransfers(Connection conn, String from) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(
                "SELECT count(*) FROM finance.card_transfer WHERE from_card_number = ?")) {
            stmt.setString(1, from);
            try (ResultSet rs = stmt.executeQuery()) {
                rs.next();
                return rs.getInt(1);
            }
        }
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
