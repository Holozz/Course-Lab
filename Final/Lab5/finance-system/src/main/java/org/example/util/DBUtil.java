package org.example.util;

import java.io.IOException;
import java.io.InputStream;
import java.sql.Connection;
import java.sql.DriverManager;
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

    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(
                properties.getProperty("url"),
                properties.getProperty("username"),
                properties.getProperty("password")
        );
    }
}