package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class FinancialProductDaoCheck {
    public static void main(String[] args) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            FinancialProduct products = new FinancialProduct(conn);
            String[] names = {"债券", "信贷资产", "股票", "大宗商品"};
            try (ResultSet rs = products.queryProductList()) {
                for (int i = 0; i < names.length; i++) {
                    if (!rs.next() || rs.getInt("产品编号") != i + 1
                            || !names[i].equals(rs.getString("产品名称"))) {
                        throw new AssertionError("产品列表与指导书初始数据不符");
                    }
                    System.out.printf("%d  %s  购买金额 %d  理财年限 %d 年%n",
                            rs.getInt("产品编号"), rs.getString("产品名称"),
                            rs.getInt("购买金额"), rs.getInt("理财年限"));
                }
            }
            try (ResultSet rs = products.queryProductById(1)) {
                if (!rs.next() || !"债券".equals(rs.getString("产品名称"))
                        || rs.getInt("购买金额") != 50000 || rs.getInt("理财年限") != 6 || rs.next()) {
                    throw new AssertionError("1 号产品详情不符");
                }
            }
            try (ResultSet rs = products.queryProductById(-1)) {
                if (rs.next()) {
                    throw new AssertionError("不存在的产品应返回空结果");
                }
            }
            System.out.println("产品列表、按编号查询和空结果测试通过。");
        }
    }
}
