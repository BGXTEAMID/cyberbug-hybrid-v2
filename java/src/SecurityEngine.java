
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.Map;

public class SecurityEngine {

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println(
                "Usage: java SecurityEngine https://authorized-host"
            );
            System.exit(1);
        }

        URI uri = URI.create(args[0]);

        if (!"https".equalsIgnoreCase(uri.getScheme())
                || uri.getHost() == null
                || uri.getUserInfo() != null) {
            throw new IllegalArgumentException(
                "HTTPS URL valid wajib digunakan"
            );
        }

        HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .followRedirects(HttpClient.Redirect.NEVER)
            .build();

        HttpRequest request = HttpRequest.newBuilder(uri)
            .timeout(Duration.ofSeconds(15))
            .header("User-Agent", "CyberBug-Hybrid/2.0")
            .GET()
            .build();

        HttpResponse<Void> response = client.send(
            request,
            HttpResponse.BodyHandlers.discarding()
        );

        Map<String, String> headers = new LinkedHashMap<>();

        for (String name : new String[] {
            "strict-transport-security",
            "content-security-policy",
            "x-content-type-options",
            "x-frame-options",
            "referrer-policy"
        }) {
            response.headers().firstValue(name)
                .ifPresent(value -> headers.put(name, value));
        }

        System.out.println("URL: " + uri);
        System.out.println("HTTP Status: " + response.statusCode());
        System.out.println("HTTPS: CONNECTED");
        System.out.println("Security Headers:");

        for (String name : new String[] {
            "strict-transport-security",
            "content-security-policy",
            "x-content-type-options",
            "x-frame-options",
            "referrer-policy"
        }) {
            System.out.println(
                name + ": " +
                headers.getOrDefault(name, "NOT PRESENT")
            );
        }
    }
}

