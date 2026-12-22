package org.example.dao;

import javax.sql.rowset.CachedRowSet;
import javax.sql.rowset.RowSetProvider;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class Client {
    private static final String SELECT_CLIENT = """
            SELECT c_id AS "客户ID", c_name AS "姓名", c_id_card AS "身份证号",
                   c_phone AS "电话号码", c_mail AS "电子邮件地址"
            FROM finance.client
            """;

    private final Connection conn;
    //依赖注入，实现多个 DAO 共享同一个传入的连接，方便后面不同操作在同一事务进行
    public Client(Connection conn) {
        this.conn = conn;
    }
    // 使用预编译语句
    public ResultSet queryClientList() throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_CLIENT + " ORDER BY c_id")) {
            return readClients(stmt);
        }
    }

    public ResultSet queryClientById(int id) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(SELECT_CLIENT + " WHERE c_id = ?")) {
            // 设置占位符（c_id = ?）的值为 id 的值
            stmt.setInt(1, id);
            return readClients(stmt);
        }
    }

    public boolean lockClientById(int id) throws SQLException {
        String sql = "SELECT c_id FROM finance.client WHERE c_id = ? FOR UPDATE";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, id);
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next();
            }
        }
    }

    // 将实验查询结果复制到内存，关闭原始语句后调用方仍能逐行读取。
    private ResultSet readClients(PreparedStatement stmt) throws SQLException {
        CachedRowSet rows = RowSetProvider.newFactory().createCachedRowSet();
        try (ResultSet rs = stmt.executeQuery()) {
            rows.populate(rs);
        }
        return rows;
    }
    // 插入客户
    public boolean insertClient(int id, String name, String idCard, String phone, String email)
            throws SQLException {
        String sql = """
                INSERT INTO finance.client (c_id, c_name, c_id_card, c_phone, c_mail)
                VALUES (?, ?, ?, ?, ?)
                """;
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, id);
            stmt.setString(2, name);
            stmt.setString(3, idCard);
            stmt.setString(4, phone);
            stmt.setString(5, email);
            return stmt.executeUpdate() == 1;
        }
    }
    // 修改客户
    public boolean updateClient(int id, String name, String phone, String email) throws SQLException {
        String sql = "UPDATE finance.client SET c_name = ?, c_phone = ?, c_mail = ? WHERE c_id = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, name);
            stmt.setString(2, phone);
            stmt.setString(3, email);
            stmt.setInt(4, id);
            return stmt.executeUpdate() == 1;
        }
    }
    // 删除客户
    public boolean deleteClient(int id) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement("DELETE FROM finance.client WHERE c_id = ?")) {
            stmt.setInt(1, id);
            return stmt.executeUpdate() == 1;
        }
    }
}
