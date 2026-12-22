package org.example.util;

import javax.sql.rowset.CachedRowSet;
import javax.sql.rowset.RowSetProvider;
import java.io.IOException;
import java.io.InputStream;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Properties;

public class DBUtil {

    private static final Properties properties = new Properties();

    static {
        try (InputStream inputStream = DBUtil.class
                .getClassLoader()
                .getResourceAsStream("db.properties")) {

            if (inputStream == null) {
                throw new IllegalStateException("找不到 db.properties");
            }

            properties.load(inputStream);

            Class.forName(properties.getProperty("driver"));

        } catch (IOException | ClassNotFoundException e) {
            throw new RuntimeException("数据库配置初始化失败", e);
        }
    }

    // 将小规模查询结果复制到内存，DAO 关闭语句后调用方仍可读取。
    public static ResultSet readRows(PreparedStatement stmt) throws SQLException {
        CachedRowSet rows = RowSetProvider.newFactory().createCachedRowSet();
        try (ResultSet rs = stmt.executeQuery()) {
            rows.populate(rs);
        }
        return rows;
    }

    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(
                properties.getProperty("url"),
                properties.getProperty("username"),
                properties.getProperty("password")
        );
    }
}
