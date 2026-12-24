package org.example.console;

import org.example.service.Service;

import java.math.BigDecimal;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.util.NoSuchElementException;
import java.util.Scanner;
import java.util.StringJoiner;

public class FlowControl {
    private static final String MENU = """

            ===== 银行金融业务管理 =====
             1. 客户列表查询
             2. 客户详细信息查询
             3. 客户基础信息修改
             4. 客户开户
             5. 客户开卡
             6. 客户销卡
             7. 客户销户
             8. 理财产品查询
             9. 理财产品申购
            10. 理财产品赎回
            11. 银行卡转账
             0. 退出
            """;

    private final Service service;
    private final Scanner input;

    public FlowControl(Service service, Scanner input) {
        this.service = service;
        this.input = input;
    }

    public void startFlow() {
        try {
            while (true) {
                System.out.print(MENU);
                int choice = readInt("请输入操作编号：");
                if (choice == 0) {
                    break;
                }
                try {
                    runOption(choice);
                } catch (IllegalArgumentException e) {
                    System.out.println(e.getMessage());
                } catch (SQLException e) {
                    if ("23505".equals(e.getSQLState())) {
                        System.out.println("操作失败，编号或需要唯一的字段已存在。");
                    } else {
                        System.out.printf("数据库操作失败（SQLSTATE %s）。%n", e.getSQLState());
                    }
                }
            }
        } catch (NoSuchElementException e) {
            // 到达输入末尾时退出，未填完的操作不会发给数据库。
        }
        System.out.println("已退出系统。");
    }

    private void runOption(int choice) throws SQLException {
        switch (choice) {
            case 1 -> printRows("客户列表", service.listClients(), "暂无客户。");
            case 2 -> showClientDetails(readPositiveInt("客户编号："));
            case 3 -> updateAccount();
            case 4 -> openAccount();
            case 5 -> {
                int clientId = readPositiveInt("客户编号：");
                String cardNumber = readRequired("卡号：");
                showResult(service.openCard(clientId, cardNumber), "开卡成功，卡片类型为储蓄卡。", "开卡失败。");
            }
            case 6 -> showResult(service.closeCard(readRequired("卡号：")), "销卡成功。", "银行卡不存在。");
            case 7 -> showResult(service.closeAccount(readPositiveInt("客户编号：")), "销户成功。", "销户失败。");
            case 8 -> printRows("理财产品", service.listProducts(), "暂无理财产品。");
            case 9 -> buyAsset();
            case 10 -> showResult(service.redeemAsset(readPositiveInt("资产编号：")), "赎回成功。", "资产不存在。");
            case 11 -> transfer();
            default -> System.out.println("无效的操作编号，请选择 0 到 11。");
        }
    }

    private void showClientDetails(int clientId) throws SQLException {
        if (printRows("客户基本信息", service.findClient(clientId), "客户不存在。")) {
            printRows("银行卡", service.listCards(clientId), "暂无银行卡。");
            printRows("理财资产", service.listAssets(clientId), "暂无理财资产。");
        }
    }

    private void openAccount() throws SQLException {
        int clientId = readPositiveInt("客户编号：");
        String name = readRequired("姓名：");
        String idCard = readRequired("身份证号：");
        String phone = readRequired("手机号：");
        String email = readEmail();
        showResult(service.openAccount(clientId, name, idCard, phone, email), "开户成功。", "开户失败。");
    }

    private void updateAccount() throws SQLException {
        int clientId = readPositiveInt("客户编号：");
        String name = readRequired("新姓名：");
        String phone = readRequired("新手机号：");
        String email = readEmail();
        showResult(service.updateAccount(clientId, name, phone, email), "修改成功。", "客户不存在。");
    }

    private void buyAsset() throws SQLException {
        int clientId = readPositiveInt("客户编号：");
        int productId = readPositiveInt("产品编号：");
        int amount = readPositiveInt("申购金额：");
        int assetId = readPositiveInt("新资产编号：");
        showResult(service.buyAsset(clientId, productId, amount, assetId), "申购成功。", "申购失败。");
    }

    private void transfer() throws SQLException {
        String fromCard = readRequired("付款卡号：");
        String toCard = readRequired("收款卡号：");
        BigDecimal amount;
        try {
            amount = new BigDecimal(readRequired("转账金额："));
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("请输入有效的转账金额。");
        }
        Service.TransferReceipt receipt = service.transfer(fromCard, toCard, amount);
        System.out.printf("转账成功。流水编号 %d，付款卡余额 %s，收款卡余额 %s。%n",
                receipt.transferId(), receipt.fromBalance().toPlainString(), receipt.toBalance().toPlainString());
    }

    private boolean printRows(String title, ResultSet rows, String emptyMessage) throws SQLException {
        try (rows) {
            System.out.println("【" + title + "】");
            if (!rows.next()) {
                System.out.println(emptyMessage);
                return false;
            }
            ResultSetMetaData metadata = rows.getMetaData();
            StringJoiner headers = new StringJoiner("\t");
            for (int column = 1; column <= metadata.getColumnCount(); column++) {
                headers.add(metadata.getColumnLabel(column));
            }
            System.out.println(headers);
            do {
                StringJoiner row = new StringJoiner("\t");
                for (int column = 1; column <= metadata.getColumnCount(); column++) {
                    String value = rows.getString(column);
                    row.add(value == null ? "" : value.stripTrailing());
                }
                System.out.println(row);
            } while (rows.next());
            return true;
        }
    }

    private int readInt(String prompt) {
        while (true) {
            try {
                return Integer.parseInt(readLine(prompt));
            } catch (NumberFormatException e) {
                System.out.println("请输入整数。");
            }
        }
    }

    private int readPositiveInt(String prompt) {
        while (true) {
            int value = readInt(prompt);
            if (value > 0) {
                return value;
            }
            System.out.println("请输入大于 0 的整数。");
        }
    }

    private String readRequired(String prompt) {
        while (true) {
            String value = readLine(prompt);
            if (!value.isEmpty()) {
                return value;
            }
            System.out.println("此项不能为空。");
        }
    }

    private String readEmail() {
        String value = readLine("邮箱（留空时保存为 NULL）：");
        return value.isEmpty() ? null : value;
    }

    private String readLine(String prompt) {
        System.out.print(prompt);
        return input.nextLine().strip();
    }

    private void showResult(boolean succeeded, String successMessage, String failureMessage) {
        System.out.println(succeeded ? successMessage : failureMessage);
    }
}
