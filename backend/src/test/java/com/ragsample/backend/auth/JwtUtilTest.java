package com.ragsample.backend.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import io.jsonwebtoken.JwtException;
import org.junit.jupiter.api.Test;

class JwtUtilTest {

    private final JwtUtil jwtUtil =
            new JwtUtil("rag-sample-test-secret-rag-sample-test-secret", 3_600_000L);

    @Test
    void generatedTokenValidatesBackToUsername() {
        String token = jwtUtil.generateToken("demo");
        assertEquals("demo", jwtUtil.validateAndGetUsername(token));
    }

    @Test
    void tamperedTokenIsRejected() {
        String token = jwtUtil.generateToken("demo");
        String tampered = token.substring(0, token.length() - 2) + "xx";
        assertThrows(JwtException.class, () -> jwtUtil.validateAndGetUsername(tampered));
    }
}
