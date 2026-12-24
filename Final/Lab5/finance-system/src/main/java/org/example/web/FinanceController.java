package org.example.web;

import org.example.service.Service;
import org.example.util.DBUtil;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import java.math.BigDecimal;
import java.sql.*;
import java.util.*;

@RestController
@RequestMapping("/api")
public class FinanceController {
    private static final String CLIENTS = """
            SELECT c_id AS id, c_name AS name, trim(c_id_card) AS id_card,
                   trim(c_phone) AS phone, trim(c_mail) AS email
            FROM finance.client
            """;
    private static final String CARDS = """
            SELECT trim(b.b_number) AS number, trim(b.b_type) AS type,
                   b.b_client_id AS client_id, c.c_name AS client_name, b.b_balance::text AS balance
            FROM finance.bank_card b LEFT JOIN finance.client c ON c.c_id = b.b_client_id
            """;
    private static final String PRODUCTS = """
            SELECT p_id AS id, p_name AS name, p_description AS description, p_amount AS amount,
                   p_year AS years FROM finance.financial_product ORDER BY p_id
            """;

    @GetMapping("/overview")
    public Map<String, Object> overview() throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            Map<String, Object> stats = query(conn, """
                    SELECT (SELECT count(*) FROM finance.client) AS clients,
                           (SELECT count(*) FROM finance.bank_card) AS cards,
                           (SELECT count(*) FROM finance.financial_product) AS products,
                           (SELECT count(*) FROM finance.financial_asset) AS assets
                    """).getFirst();
            return Map.of("stats", stats,
                    "clients", query(conn, CLIENTS + " ORDER BY c_id LIMIT 5"),
                    "products", query(conn, PRODUCTS + " LIMIT 4"));
        }
    }

    @GetMapping("/clients")
    public List<Map<String, Object>> clients() throws SQLException {
        return query(CLIENTS + " ORDER BY c_id");
    }

    @GetMapping("/clients/{id}")
    public Map<String, Object> client(@PathVariable int id) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            var rows = query(conn, CLIENTS + " WHERE c_id = ?", id);
            if (rows.isEmpty()) {
                throw new MissingRecord("客户不存在。");
            }
            return Map.of("client", rows.getFirst(),
                    "cards", query(conn, CARDS + " WHERE b.b_client_id = ? ORDER BY b.b_number", id));
        }
    }

    @PostMapping(value = "/clients", consumes = "application/json")
    public void openAccount(@RequestBody Account request) throws SQLException {
        mutate(service -> {
            service.openAccount(positive(request.id(), "客户编号"),
                    required(request.name(), "姓名", 100), required(request.idCard(), "身份证号", 20),
                    required(request.phone(), "手机号", 20), email(request.email()));
            return null;
        });
    }

    @PutMapping(value = "/clients/{id}", consumes = "application/json")
    public void updateAccount(@PathVariable int id, @RequestBody Account request) throws SQLException {
        mutate(service -> {
            ensureFound(service.updateAccount(id, required(request.name(), "姓名", 100),
                    required(request.phone(), "手机号", 20), email(request.email())), "客户不存在。");
            return null;
        });
    }

    @DeleteMapping("/clients/{id}")
    public void closeAccount(@PathVariable int id) throws SQLException {
        mutate(service -> service.closeAccount(id));
    }

    @GetMapping("/cards")
    public List<Map<String, Object>> cards() throws SQLException {
        return query(CARDS + " ORDER BY b.b_client_id, b.b_number");
    }

    @PostMapping(value = "/cards", consumes = "application/json")
    public void openCard(@RequestBody NewCard request) throws SQLException {
        mutate(service -> service.openCard(positive(request.clientId(), "客户编号"),
                required(request.number(), "卡号", 30)));
    }

    @DeleteMapping("/cards")
    public void closeCard(@RequestParam String number) throws SQLException {
        mutate(service -> {
            ensureFound(service.closeCard(required(number, "卡号", 30)), "银行卡不存在。");
            return null;
        });
    }

    @GetMapping("/products")
    public List<Map<String, Object>> products() throws SQLException {
        return query(PRODUCTS);
    }

    @GetMapping("/assets")
    public Map<String, Object> assets(@RequestParam(required = false) Integer clientId,
                                      @RequestParam(required = false) Integer afterId) throws SQLException {
        StringBuilder sql = new StringBuilder("""
                SELECT a_id AS id, a_client_id AS client_id, a_product_id AS product_id,
                       a_type AS type, trim(a_status) AS status, a_quantity AS amount,
                       a_income AS income, to_char(a_purchase_time, 'YYYY-MM-DD') AS purchase_date
                FROM finance.financial_asset WHERE 1 = 1
                """);
        List<Integer> args = new ArrayList<>();
        if (clientId != null) {
            sql.append(" AND a_client_id = ?");
            args.add(clientId);
        }
        if (afterId != null) {
            sql.append(" AND a_id > ?");
            args.add(afterId);
        }
        sql.append(" ORDER BY a_id LIMIT 13");
        var rows = query(sql.toString(), args.toArray());
        boolean more = rows.size() > 12;
        return Map.of("rows", more ? rows.subList(0, 12) : rows, "hasMore", more);
    }

    @PostMapping(value = "/assets", consumes = "application/json")
    public void buyAsset(@RequestBody Purchase request) throws SQLException {
        mutate(service -> service.buyAsset(positive(request.clientId(), "客户编号"),
                positive(request.productId(), "产品编号"), positive(request.amount(), "申购金额"),
                positive(request.assetId(), "资产编号")));
    }

    @DeleteMapping("/assets/{id}")
    public void redeemAsset(@PathVariable int id) throws SQLException {
        mutate(service -> {
            ensureFound(service.redeemAsset(id), "资产不存在。");
            return null;
        });
    }

    @GetMapping("/transfers")
    public List<Map<String, Object>> transfers(@RequestParam(required = false) String card) throws SQLException {
        String sql = """
                SELECT transfer_id::text AS id, trim(from_card_number) AS from_card,
                       trim(to_card_number) AS to_card, amount::text AS amount,
                       to_char(transferred_at, 'YYYY-MM-DD HH24:MI:SS') AS transferred_at
                FROM finance.card_transfer
                """;
        if (card == null || card.isBlank()) {
            return query(sql + " ORDER BY transfer_id DESC LIMIT 100");
        }
        String number = required(card, "卡号", 30);
        return query(sql + " WHERE from_card_number = ? OR to_card_number = ? ORDER BY transfer_id DESC LIMIT 100",
                number, number);
    }

    @PostMapping(value = "/transfers", consumes = "application/json")
    public Map<String, String> transfer(@RequestBody Transfer request) throws SQLException {
        var receipt = mutate(service -> service.transfer(request.fromCard(), request.toCard(), request.amount()));
        return Map.of("id", Long.toString(receipt.transferId()), "fromBalance", receipt.fromBalance().toPlainString(),
                "toBalance", receipt.toBalance().toPlainString());
    }

    @ExceptionHandler({IllegalArgumentException.class, HttpMessageNotReadableException.class,
            MethodArgumentTypeMismatchException.class})
    public ResponseEntity<Map<String, String>> invalid(Exception e) {
        return error(400, e instanceof IllegalArgumentException ? e.getMessage() : "请求字段格式不正确。");
    }

    @ExceptionHandler(MissingRecord.class)
    public ResponseEntity<Map<String, String>> missing(MissingRecord e) {
        return error(404, e.getMessage());
    }

    @ExceptionHandler(SQLException.class)
    public ResponseEntity<Map<String, String>> databaseError(SQLException e) {
        String state = Objects.toString(e.getSQLState(), "");
        if ("23505".equals(state)) return error(409, "编号或需要唯一的字段已存在。");
        if ("22003".equals(state)) return error(400, "数值超过允许范围，操作已取消。");
        if ("42P01".equals(state) || "42703".equals(state)) return error(503, "数据库尚未完成建表或进阶迁移。");
        return error(503, "数据库操作失败，请检查本地 openGauss 是否运行。");
    }

    private ResponseEntity<Map<String, String>> error(int status, String message) {
        return ResponseEntity.status(status).body(Map.of("message", message));
    }

    private static int positive(int value, String field) {
        if (value <= 0) throw new IllegalArgumentException(field + "必须是正整数。");
        return value;
    }

    private static String required(String value, String field, int length) {
        String normalized = value == null ? "" : value.strip();
        if (normalized.isEmpty() || normalized.length() > length)
            throw new IllegalArgumentException(field + "长度应为 1 到 " + length + "。");
        return normalized;
    }

    private static String email(String value) {
        return value == null || value.isBlank() ? null : required(value, "邮箱", 30);
    }

    private static void ensureFound(boolean found, String message) {
        if (!found) throw new MissingRecord(message);
    }

    private List<Map<String, Object>> query(String sql, Object... params) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            return query(conn, sql, params);
        }
    }

    private List<Map<String, Object>> query(Connection conn, String sql, Object... params) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            for (int i = 0; i < params.length; i++) {
                stmt.setObject(i + 1, params[i]);
            }
            try (ResultSet rs = stmt.executeQuery()) {
                var metadata = rs.getMetaData();
                List<Map<String, Object>> rows = new ArrayList<>();
                while (rs.next()) {
                    Map<String, Object> row = new LinkedHashMap<>();
                    for (int column = 1; column <= metadata.getColumnCount(); column++) {
                        row.put(metadata.getColumnLabel(column), rs.getObject(column));
                    }
                    rows.add(row);
                }
                return rows;
            }
        }
    }

    private <T> T mutate(Operation<T> op) throws SQLException {
        try (Connection conn = DBUtil.getConnection()) {
            return op.run(new Service(conn));
        }
    }

    @FunctionalInterface
    private interface Operation<T> {
        T run(Service service) throws SQLException;
    }

    private static class MissingRecord extends RuntimeException {
        MissingRecord(String message) {
            super(message);
        }
    }

    public record Account(int id, String name, String idCard, String phone, String email) {}
    public record NewCard(int clientId, String number) {}
    public record Purchase(int clientId, int productId, int amount, int assetId) {}
    public record Transfer(String fromCard, String toCard, BigDecimal amount) {}
}
