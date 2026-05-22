package com.ragsample.backend.chat;

public record ChatRequest(Long conversationId, String message) {
}
