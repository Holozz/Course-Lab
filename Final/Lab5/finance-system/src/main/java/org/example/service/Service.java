package org.example.service;

import org.example.dao.BankCard;
import org.example.dao.CardTransfer;
import org.example.dao.Client;
import org.example.dao.FinancialAsset;
import org.example.dao.FinancialProduct;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Savepoint;

public class Service {
    private static final BigDecimal MAX_CARD_BALANCE = new BigDecimal("9999999999999999.99");
    private final Connection conn;
    private final Client clients;
    private final BankCard cards;
    private final FinancialProduct products;
    private final FinancialAsset assets;
    private final CardTransfer transfers;

    public Service(Connection conn) {
        this.conn = conn;
        clients = new Client(conn);
        cards = new BankCard(conn);
        products = new FinancialProduct(conn);
        assets = new FinancialAsset(conn);
        transfers = new CardTransfer(conn);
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
        return inTransaction(() -> {
            BigDecimal balance = cards.lockBalance(cardNumber);
            if (balance == null) {
                return false;
            }
            if (balance.signum() != 0) {
                throw new IllegalArgumentException("银行卡余额未清零，不能销卡。");
            }
            return cards.deleteBankCardByCardNumber(cardNumber);
        });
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

    public record TransferReceipt(long transferId, BigDecimal fromBalance, BigDecimal toBalance) {
    }

    public TransferReceipt transfer(String fromCard, String toCard, BigDecimal amount) throws SQLException {
        String source = normalizeCardNumber(fromCard);
        String target = normalizeCardNumber(toCard);
        if (source.equals(target)) {
            throw new IllegalArgumentException("付款卡和收款卡必须不同。");
        }
        if (amount == null || amount.signum() <= 0 || amount.scale() > 2
                || amount.compareTo(MAX_CARD_BALANCE) > 0) {
            throw new IllegalArgumentException("金额必须大于 0、最多两位小数，且在数据库金额范围内。");
        }
        BigDecimal money = amount.setScale(2);
        return inTransaction(() -> applyTransfer(source, target, money));
    }

    private TransferReceipt applyTransfer(String source, String target, BigDecimal amount) throws SQLException {
        // 不论转账方向，都按卡号顺序锁行。
        boolean sourceFirst = source.compareTo(target) < 0;
        BigDecimal first = cards.lockBalance(sourceFirst ? source : target);
        BigDecimal second = cards.lockBalance(sourceFirst ? target : source);
        BigDecimal sourceBalance = sourceFirst ? first : second;
        BigDecimal targetBalance = sourceFirst ? second : first;
        if (sourceBalance == null || targetBalance == null) {
            throw new IllegalArgumentException(sourceBalance == null ? "付款卡不存在。" : "收款卡不存在。");
        }
        if (sourceBalance.compareTo(amount) < 0) {
            throw new IllegalArgumentException("余额不足，转账未执行。");
        }
        BigDecimal newSourceBalance = sourceBalance.subtract(amount);
        BigDecimal newTargetBalance = targetBalance.add(amount);
        cards.updateBalance(source, newSourceBalance);
        cards.updateBalance(target, newTargetBalance);
        long transferId = transfers.insert(source, target, amount);
        return new TransferReceipt(transferId, newSourceBalance, newTargetBalance);
    }

    private String normalizeCardNumber(String value) {
        String number = value == null ? "" : value.strip();
        if (number.isEmpty() || number.length() > 30) {
            throw new IllegalArgumentException("卡号长度必须为 1 到 30。");
        }
        return number;
    }

    // 开卡、申购和销户锁定同一客户行，让检查和写入在同一事务中执行。
    private boolean withLockedClient(int clientId, TransactionOperation<Boolean> operation) throws SQLException {
        return inTransaction(() -> {
            if (!clients.lockClientById(clientId)) {
                throw new IllegalArgumentException("客户不存在。");
            }
            return operation.run();
        });
    }

    private <T> T inTransaction(TransactionOperation<T> operation) throws SQLException {
        boolean ownsTransaction = conn.getAutoCommit();
        Savepoint savepoint = null;
        if (ownsTransaction) {
            conn.setAutoCommit(false);
        } else {
            savepoint = conn.setSavepoint();
        }
        T result;
        try {
            result = operation.run();
            if (ownsTransaction) {
                conn.commit();
            } else {
                conn.releaseSavepoint(savepoint);
            }
        } catch (SQLException | RuntimeException e) {
            try {
                if (ownsTransaction) {
                    conn.rollback();
                    conn.setAutoCommit(true);
                } else {
                    conn.rollback(savepoint);
                    conn.releaseSavepoint(savepoint);
                }
            } catch (SQLException rollbackError) {
                e.addSuppressed(rollbackError);
                try {
                    conn.close();
                } catch (SQLException closeError) {
                    e.addSuppressed(closeError);
                }
            }
            throw e;
        }
        if (ownsTransaction) {
            conn.setAutoCommit(true);
        }
        return result;
    }

    @FunctionalInterface
    private interface TransactionOperation<T> {
        T run() throws SQLException;
    }
}
