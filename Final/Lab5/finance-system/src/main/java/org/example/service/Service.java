package org.example.service;

import org.example.dao.BankCard;
import org.example.dao.Client;
import org.example.dao.FinancialAsset;
import org.example.dao.FinancialProduct;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class Service {
    private final Connection conn;
    private final Client clients;
    private final BankCard cards;
    private final FinancialProduct products;
    private final FinancialAsset assets;

    public Service(Connection conn) {
        this.conn = conn;
        clients = new Client(conn);
        cards = new BankCard(conn);
        products = new FinancialProduct(conn);
        assets = new FinancialAsset(conn);
    }

    public ResultSet listClients() throws SQLException {
        return clients.queryClientList();
    }

    public ResultSet findClient(int clientId) throws SQLException {
        return clients.queryClientById(clientId);
    }

    public ResultSet listCards(int clientId) throws SQLException {
        return cards.queryBankCardByClientId(clientId);
    }

    public ResultSet listAssets(int clientId) throws SQLException {
        return assets.queryAssetByClientId(clientId);
    }

    public ResultSet listProducts() throws SQLException {
        return products.queryProductList();
    }

    public boolean openAccount(int clientId, String name, String idCard, String phone, String email)
            throws SQLException {
        return clients.insertClient(clientId, name, idCard, phone, email);
    }

    public boolean updateAccount(int clientId, String name, String phone, String email) throws SQLException {
        return clients.updateClient(clientId, name, phone, email);
    }

    public boolean openCard(int clientId, String cardNumber) throws SQLException {
        return withLockedClient(clientId, () -> cards.insertBankCard(cardNumber, "储蓄卡", clientId));
    }

    public boolean closeCard(String cardNumber) throws SQLException {
        return cards.deleteBankCardByCardNumber(cardNumber);
    }

    public boolean closeAccount(int clientId) throws SQLException {
        return withLockedClient(clientId, () -> {
            int cardCount = cards.countOfBankCards(clientId);
            if (cardCount > 0) {
                throw new IllegalArgumentException("客户还有 " + cardCount + " 张银行卡，请先销卡。");
            }
            int assetCount = assets.countOfAssetRecords(clientId);
            if (assetCount > 0) {
                throw new IllegalArgumentException("客户还有 " + assetCount + " 条理财资产，请先赎回。");
            }
            return clients.deleteClient(clientId);
        });
    }

    public boolean buyAsset(int clientId, int productId, int amount, int assetId) throws SQLException {
        if (amount <= 0) {
            throw new IllegalArgumentException("申购金额必须大于 0。");
        }
        return withLockedClient(clientId, () -> {
            try (ResultSet product = products.queryProductById(productId)) {
                if (!product.next()) {
                    throw new IllegalArgumentException("理财产品不存在。");
                }
            }
            return assets.insertAssetRecord(assetId, clientId, productId, 1, amount);
        });
    }

    public boolean redeemAsset(int assetId) throws SQLException {
        return assets.deleteAssetRecordById(assetId);
    }

    // 开卡、申购和销户锁定同一客户行，让检查和写入在同一事务中执行。
    private boolean withLockedClient(int clientId, ClientOperation operation) throws SQLException {
        boolean ownsTransaction = conn.getAutoCommit();
        if (ownsTransaction) {
            conn.setAutoCommit(false);
        }
        boolean changed;
        try {
            if (!clients.lockClientById(clientId)) {
                throw new IllegalArgumentException("客户不存在。");
            }
            changed = operation.run();
            if (ownsTransaction) {
                conn.commit();
            }
        } catch (SQLException | RuntimeException e) {
            if (ownsTransaction) {
                try {
                    conn.rollback();
                    conn.setAutoCommit(true);
                } catch (SQLException rollbackError) {
                    e.addSuppressed(rollbackError);
                    try {
                        conn.close();
                    } catch (SQLException closeError) {
                        e.addSuppressed(closeError);
                    }
                }
            }
            throw e;
        }
        if (ownsTransaction) {
            conn.setAutoCommit(true);
        }
        return changed;
    }

    @FunctionalInterface
    private interface ClientOperation {
        boolean run() throws SQLException;
    }
}
