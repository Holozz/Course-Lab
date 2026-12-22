package org.example;

import org.example.console.FlowControl;
import org.example.service.Service;
import org.example.util.DBUtil;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.Scanner;

public class Main {

    public static void main(String[] args) {

        try (Connection conn = DBUtil.getConnection();
             Scanner input = new Scanner(System.in)) {
            new FlowControl(new Service(conn), input).startFlow();
        } catch (SQLException e) {
            System.err.printf("数据库连接异常（SQLSTATE %s）。%n", e.getSQLState());
        }
    }
}
