package org.example.init;

import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

public class InitTable {
    public static void main(String[] args) throws SQLException {
        // 复用之前的数据库连接工具类，获取数据库连接
        try (Connection conn = DBUtil.getConnection();
             // 建立连接之后需要 statement 向数据库发送 SQL 语句
             Statement stmt = conn.createStatement()) {
            // 关闭事务自动提交，保证原子性
            conn.setAutoCommit(false);
            try {
                createClient(stmt);
                createBankCard(stmt);
                createFinancialProduct(stmt);
                createFinancialAsset(stmt);
                conn.commit();
            } catch (SQLException e) {
                conn.rollback();
                throw e;
            }
        }
        System.out.println("数据表初始化完成，已保留原有表和数据。");
    }
    // 实际执行语句编写
    private static void createClient(Statement stmt) throws SQLException {
        stmt.executeUpdate("""
                CREATE TABLE IF NOT EXISTS finance.client (
                    c_id INT PRIMARY KEY,
                    c_name VARCHAR(100) NOT NULL,
                    c_id_card CHAR(20) UNIQUE NOT NULL,
                    c_phone CHAR(20) UNIQUE NOT NULL,
                    c_mail CHAR(30) UNIQUE
                )
                """);
    }

    private static void createBankCard(Statement stmt) throws SQLException {
        stmt.executeUpdate("""
                CREATE TABLE IF NOT EXISTS finance.bank_card (
                    b_number CHAR(30) PRIMARY KEY,
                    b_type CHAR(20) NOT NULL,
                    b_client_id INT NOT NULL
                )
                """);
    }

    private static void createFinancialProduct(Statement stmt) throws SQLException {
        stmt.executeUpdate("""
                CREATE TABLE IF NOT EXISTS finance.financial_product (
                    p_id INT PRIMARY KEY,
                    p_name VARCHAR(100) NOT NULL,
                    p_description VARCHAR(1000),
                    p_amount INT,
                    p_year INT
                )
                """);
    }

    private static void createFinancialAsset(Statement stmt) throws SQLException {
        stmt.executeUpdate("""
                CREATE TABLE IF NOT EXISTS finance.financial_asset (
                    a_id INT PRIMARY KEY,
                    a_client_id INT NOT NULL,
                    a_product_id INT NOT NULL,
                    a_type INT NOT NULL,
                    a_status CHAR(20),
                    a_quantity INT,
                    a_income INT,
                    a_purchase_time DATE
                )
                """);
    }
}
