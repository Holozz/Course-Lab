package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class FinancialAssetDaoCheck {
    public static void main(String[] args) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            conn.setAutoCommit(false);
            FinancialAsset assets = new FinancialAsset(conn);
            try {
                int total = 0;
                try (ResultSet rs = assets.queryAssetList()) {
                    while (rs.next()) {
                        total++;
                    }
                }
                System.out.println("当前资产总数：" + total);
                try (ResultSet rs = assets.queryAssetById(1)) {
                    check(rs.next() && rs.getInt("客户ID") == 1 && rs.getInt("产品编号") == 1,
                            "1 号资产与初始数据不符");
                }
                int before = assets.countOfAssetRecords(1);
                System.out.println("申购前，1 号客户资产数：" + before);

                // 按指导书使用 5 号资产，若该主键已存在，插入失败后直接回滚。
                check(assets.insertAssetRecord(5, 1, 2, 1, 666), "申购失败");
                try (ResultSet rs = assets.queryAssetById(5)) {
                    check(rs.next() && rs.getInt("客户ID") == 1 && rs.getInt("产品编号") == 2
                            && rs.getInt("产品类型") == 1 && rs.getInt("金额") == 666
                            && "可用".equals(rs.getString("状态").trim())
                            && rs.getInt("收益金额") == 0 && !rs.wasNull()
                            && rs.getDate("申购时间") != null, "新资产字段不符");
                    System.out.printf("5 号资产：产品 2，金额 666，状态可用，收益 0，申购日期 %s%n",
                            rs.getDate("申购时间"));
                }
                int count = 0;
                boolean found = false;
                try (ResultSet rs = assets.queryAssetByClientId(1)) {
                    while (rs.next()) {
                        check(rs.getInt("客户ID") == 1, "查询到了其他客户的资产");
                        if (rs.getInt("资产编号") == 5) {
                            found = true;
                        }
                        count++;
                    }
                }
                check(found && count == before + 1 && assets.countOfAssetRecords(1) == count,
                        "申购后客户资产列表或数量不符");
                System.out.println("申购后，1 号客户资产数：" + count);

                check(assets.deleteAssetRecordById(5), "赎回失败");
                try (ResultSet rs = assets.queryAssetById(5)) {
                    check(!rs.next(), "赎回后仍能查到 5 号资产");
                }
                check(!assets.deleteAssetRecordById(5), "重复赎回应返回 false");
                int after = assets.countOfAssetRecords(1);
                check(after == before, "赎回后资产数不符");
                System.out.println("赎回后，1 号客户资产数：" + after + "，重复赎回返回 false。");
            } finally {
                conn.rollback();
            }
            System.out.println("资产 DAO 测试通过，测试事务已回滚。");
        }
    }

    private static void check(boolean passed, String message) {
        if (!passed) {
            throw new AssertionError(message);
        }
    }
}
