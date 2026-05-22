package com.ragsample.backend.chat;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.MediaType;
import org.springframework.http.codec.ServerSentEvent;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Flux;

@Component
public class AiServerClient {

    private final WebClient webClient;
    private final ObjectMapper objectMapper = new ObjectMapper();

    public AiServerClient(@Value("${app.ai-server.base-url}") String baseUrl) {
        this.webClient = WebClient.builder().baseUrl(baseUrl).build();
    }

    public Flux<String> streamTokens(String message) {
        return webClient.post()
                .uri("/chat")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(Map.of("message", message))
                .retrieve()
                .bodyToFlux(new ParameterizedTypeReference<ServerSentEvent<String>>() { })
                .mapNotNull(event -> extractToken(event.data()));
    }

    private String extractToken(String data) {
        if (data == null) {
            return null;
        }
        try {
            JsonNode node = objectMapper.readTree(data);
            return node.has("token") ? node.get("token").asText() : null;
        } catch (Exception ex) {
            return null;
        }
    }
}
