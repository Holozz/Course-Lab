package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class BankCardDaoCheck {
    private static final String TEST_CARD = "card_number_01";

    public static void main(String[] args) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            conn.setAutoCommit(false);
            BankCard cards = new BankCard(conn);
            try {
                int total = 0;
                try (ResultSet rs = cards.queryBankCardList()) {
                    while (rs.next()) {
                        total++;
                    }
                }
                System.out.println("当前银行卡总数：" + total);
                int before = cards.countOfBankCards(1);
                System.out.println("开卡前，1 号客户持卡数：" + before);
                check(cards.insertBankCard(TEST_CARD, "储蓄卡", 1), "开卡失败");
                try (ResultSet rs = cards.queryBankCardByCardNumber(TEST_CARD)) {
                    check(rs.next() && TEST_CARD.equals(rs.getString("银行卡号").trim())
                            && "储蓄卡".equals(rs.getString("卡片类型").trim())
                            && rs.getInt("客户ID") == 1, "按卡号查询结果不符");
                    System.out.println("按卡号查询通过：" + TEST_CARD + "，储蓄卡，客户 1");
                }
                checkCards(cards, before + 1, true);
                check(cards.deleteBankCardByCardNumber(TEST_CARD), "销卡失败");
                checkCards(cards, before, false);
                check(!cards.deleteBankCardByCardNumber(TEST_CARD), "重复销卡应返回 false");
            } finally {
                conn.rollback();
            }
            System.out.println("银行卡 DAO 测试通过，测试事务已回滚。");
        }
    }

    private static void checkCards(BankCard cards, int expected, boolean expectTestCard) throws SQLException {
        int count = 0;
        boolean found = false;
        try (ResultSet rs = cards.queryBankCardByClientId(1)) {
            while (rs.next()) {
                check(rs.getInt("客户ID") == 1, "查到了其他客户的卡");
                if (TEST_CARD.equals(rs.getString("银行卡号").trim())) {
                    found = true;
                }
                count++;
            }
        }
        check(found == expectTestCard, "测试卡状态不符");
        check(count == expected && cards.countOfBankCards(1) == expected, "持卡数量不符");
        System.out.println((expectTestCard ? "开卡后" : "销卡后") + "，1 号客户持卡数：" + count);
    }

    private static void check(boolean passed, String message) {
        if (!passed) {
            throw new AssertionError(message);
        }
    }
}
