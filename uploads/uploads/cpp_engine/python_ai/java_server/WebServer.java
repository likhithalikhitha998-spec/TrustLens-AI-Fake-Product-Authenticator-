import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpExchange;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class WebServer {
    public static void main(String[] args) throws Exception {
        Files.createDirectories(Paths.get("backend/uploads"));
        HttpServer server = HttpServer.create(new InetSocketAddress(8080), 0);

        // Serve Frontend Static Files (HTML, CSS, JS)
        server.createContext("/", ex -> serveStatic(ex, "frontend/index.html", "text/html; charset=UTF-8"));
        server.createContext("/style.css", ex -> serveStatic(ex, "frontend/style.css", "text/css; charset=UTF-8"));
        server.createContext("/app.js", ex -> serveStatic(ex, "frontend/app.js", "application/javascript; charset=UTF-8"));

        // Backend REST APIs
        server.createContext("/api/auth", WebServer::handleAuth);
        server.createContext("/api/history", WebServer::handleHistory);
        server.createContext("/api/analyze", WebServer::handleAnalyze);

        server.setExecutor(null);
        System.out.println("==========================================");
        System.out.println("TrustLens AI live at: http://localhost:8080");
        System.out.println("==========================================");
        server.start();
    }

    private static void serveStatic(HttpExchange ex, String filePath, String contentType) throws IOException {
        byte[] data = Files.readAllBytes(Paths.get(filePath));
        ex.getResponseHeaders().set("Content-Type", contentType);
        ex.getResponseHeaders().set("Cache-Control", "no-store");
        ex.sendResponseHeaders(200, data.length);
        try (OutputStream os = ex.getResponseBody()) {
            os.write(data);
        }
    }

    private static void handleAuth(HttpExchange exchange) throws IOException {
        if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
            exchange.sendResponseHeaders(405, -1);
            return;
        }
        String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        String[] parts = body.split("\\|", 3);
        String mode = parts[0];
        String user = decodeB64(parts[1]);
        String pass = decodeB64(parts[2]);

        Map<String, String> res = new LinkedHashMap<>();
        runProcess(res, "python", "backend/python_ai/auth_db.py", mode, user, pass);
        String status = res.getOrDefault("AUTH_STATUS", "FAIL|Server error");
        String[] sp = status.split("\\|", 2);

        String json = "{\"status\":\"" + escapeJson(sp[0]) + "\",\"message\":\"" + escapeJson(sp.length > 1 ? sp[1] : "") + "\"}";
        sendJson(exchange, json);
    }

    private static void handleHistory(HttpExchange exchange) throws IOException {
        String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        String user = decodeB64(body.trim());
        Map<String, String> res = new LinkedHashMap<>();
        runProcess(res, "python", "backend/python_ai/auth_db.py", "list", user);
        sendJson(exchange, res.getOrDefault("HISTORY_JSON", "[]"));
    }

    private static void handleAnalyze(HttpExchange exchange) throws IOException {
        if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
            exchange.sendResponseHeaders(405, -1);
            return;
        }
        String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        String[] parts = body.split("\\|", 4);

        String username = decodeB64(parts[0]);
        String category = decodeB64(parts[1]);
        String reviews = decodeB64(parts[2]);
        byte[] imageBytes = Base64.getDecoder().decode(parts[3]);

        Path reviewFile = Paths.get("backend/uploads/temp_reviews.txt");
        Path imageFile = Paths.get("backend/uploads/temp_product.jpg");
        Files.writeString(reviewFile, reviews, StandardCharsets.UTF_8);
        Files.write(imageFile, imageBytes);

        Map<String, String> results = new LinkedHashMap<>();
        boolean isWin = System.getProperty("os.name").toLowerCase().contains("win");
        String cppBinary = isWin ? "backend/cpp_engine/fast_duplicate.exe" : "./backend/cpp_engine/fast_duplicate";

        runProcess(results, cppBinary, reviewFile.toString());
        runProcess(results, "python", "backend/python_ai/image_check.py", imageFile.toString(), category);
        runProcess(results, "python", "backend/python_ai/review_check.py", reviewFile.toString());
        runProcess(results, "python", "backend/python_ai/gpt_summary.py",
                results.getOrDefault("TRUST_SCORE", "0"),
                results.getOrDefault("IMAGE_VERDICT", "-"),
                results.getOrDefault("DETECTED_OBJECT", "-"),
                results.getOrDefault("DUPLICATE_RATE", "0%"),
                results.getOrDefault("FAKE_COUNT", "-"));

        runProcess(results, "python", "backend/python_ai/auth_db.py", "save",
                username.isEmpty() ? "guest" : username,
                category.isEmpty() ? "General" : category,
                results.getOrDefault("TRUST_SCORE", "0") + "%",
                results.getOrDefault("IMAGE_VERDICT", "-"),
                results.getOrDefault("FAKE_COUNT", "-"));

        StringBuilder json = new StringBuilder("{");
        int i = 0;
        for (Map.Entry<String, String> entry : results.entrySet()) {
            if (i++ > 0) json.append(",");
            if ("HISTORY_JSON".equals(entry.getKey())) {
                json.append("\"HISTORY\":").append(entry.getValue());
            } else if ("REVIEW_DETAILS_JSON".equals(entry.getKey())) {
                json.append("\"REVIEW_DETAILS\":").append(entry.getValue());
            } else {
                json.append("\"").append(escapeJson(entry.getKey())).append("\":\"")
                    .append(escapeJson(entry.getValue())).append("\"");
            }
        }
        json.append("}");
        sendJson(exchange, json.toString());
    }

    private static String decodeB64(String s) {
        return new String(Base64.getDecoder().decode(s), StandardCharsets.UTF_8);
    }

    private static void sendJson(HttpExchange exchange, String jsonStr) throws IOException {
        byte[] resp = jsonStr.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json; charset=UTF-8");
        exchange.sendResponseHeaders(200, resp.length);
        try (OutputStream os = exchange.getResponseBody()) {
            os.write(resp);
        }
    }

    private static void runProcess(Map<String, String> map, String... cmd) {
        try {
            ProcessBuilder pb = new ProcessBuilder(cmd);
            pb.redirectErrorStream(true);
            Process p = pb.start();
            try (BufferedReader br = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = br.readLine()) != null) {
                    if (line.contains("=")) {
                        String[] kv = line.split("=", 2);
                        map.put(kv[0].trim(), kv[1].trim());
                    }
                }
            }
            p.waitFor();
        } catch (Exception e) {
            map.put("ERROR", e.getMessage());
        }
    }

    private static String escapeJson(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", " ").replace("\r", "");
    }
}
