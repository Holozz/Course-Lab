package org.example.dao;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class ClientDaoCheck {
    public static void main(String[] args) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            conn.setAutoCommit(false);
            Client client = new Client(conn);
            try {
                int count = 0;
                try (ResultSet rs = client.queryClientList()) {
                    while (rs.next()) {
                        count++;
                    }
                }
                System.out.println("当前客户数：" + count);

                // 指导书使用 11 号客户。若该编号已被占用，插入会失败，不会修改原客户。
                check(client.insertClient(11, "name01", "idCard01", "phone01", "email01"), "插入失败");
                checkClient(client, "name01", "phone01", "email01");
                check(client.updateClient(11, "name11", "phone11", "email11"), "修改失败");
                checkClient(client, "name11", "phone11", "email11");
                check(client.deleteClient(11), "删除失败");
                try (ResultSet rs = client.queryClientById(11)) {
                    check(!rs.next(), "删除后仍能查到客户");
                }
                check(!client.deleteClient(11), "重复删除应返回 false");
                System.out.println("删除后查无此人，重复删除返回 false。");
            } finally {
                conn.rollback();
            }
            System.out.println("客户 DAO 测试通过，测试事务已回滚。");
        }
    }

    private static void checkClient(Client client, String name, String phone, String email) throws SQLException {
        try (ResultSet rs = client.queryClientById(11)) {
            check(rs.next(), "未查到 11 号客户");
            check(rs.getInt("客户ID") == 11 && name.equals(rs.getString("姓名"))
                    && "idCard01".equals(rs.getString("身份证号").trim())
                    && phone.equals(rs.getString("电话号码").trim())
                    && email.equals(rs.getString("电子邮件地址").trim()), "客户信息不匹配");
            System.out.printf("查询核对通过：11，%s，%s，%s%n", name, phone, email);
        }
    }

    private static void check(boolean passed, String message) {
        if (!passed) {
            throw new AssertionError(message);
        }
    }
}
