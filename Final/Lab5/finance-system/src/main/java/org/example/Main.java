package org.example;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class Main {

    public static void main(String[] args) {

        String sql = """
                SELECT current_database(),
                       current_user,
                       current_schema(),
                       version()
                """;

        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(sql)) {

            System.out.println("数据库连接成功！");

            if (rs.next()) {
                System.out.println("当前数据库：" + rs.getString(1));
                System.out.println("当前用户：" + rs.getString(2));
                System.out.println("当前模式：" + rs.getString(3));
                System.out.println("数据库版本：" + rs.getString(4));
            }

        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}