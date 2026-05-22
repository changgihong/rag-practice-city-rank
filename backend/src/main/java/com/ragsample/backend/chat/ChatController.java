package com.ragsample.backend.chat;

import com.ragsample.backend.conversation.Conversation;
import com.ragsample.backend.conversation.ConversationRepository;
import com.ragsample.backend.conversation.Message;
import com.ragsample.backend.conversation.MessageRepository;
import com.ragsample.backend.user.User;
import com.ragsample.backend.user.UserRepository;
import java.io.IOException;
import java.security.Principal;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;
import reactor.core.Disposable;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    private final AiServerClient aiServerClient;
    private final MessageRepository messageRepository;
    private final ConversationRepository conversationRepository;
    private final UserRepository userRepository;

    public ChatController(
            AiServerClient aiServerClient,
            MessageRepository messageRepository,
            ConversationRepository conversationRepository,
            UserRepository userRepository) {
        this.aiServerClient = aiServerClient;
        this.messageRepository = messageRepository;
        this.conversationRepository = conversationRepository;
        this.userRepository = userRepository;
    }

    @PostMapping
    public SseEmitter chat(@RequestBody ChatRequest request, Principal principal) {
        Conversation conversation = currentConversation(request.conversationId(), principal);
        messageRepository.save(
                new Message(conversation.getId(), "user", request.message()));

        SseEmitter emitter = new SseEmitter(0L);
        StringBuilder answer = new StringBuilder();
        AtomicReference<Disposable> subscriptionRef = new AtomicReference<>();

        Runnable dispose = () -> {
            Disposable subscription = subscriptionRef.get();
            if (subscription != null && !subscription.isDisposed()) {
                subscription.dispose();
            }
        };
        emitter.onCompletion(dispose);
        emitter.onTimeout(dispose);
        emitter.onError(error -> dispose.run());

        Disposable subscription = aiServerClient.streamTokens(request.message()).subscribe(
                token -> {
                    try {
                        answer.append(token);
                        send(emitter, Map.of("token", token));
                    } catch (IOException ex) {
                        dispose.run();
                        emitter.completeWithError(ex);
                    }
                },
                emitter::completeWithError,
                () -> {
                    try {
                        messageRepository.save(new Message(
                                conversation.getId(), "assistant", answer.toString()));
                        send(emitter, Map.of("done", true));
                        emitter.complete();
                    } catch (Exception ex) {
                        emitter.completeWithError(ex);
                    }
                });
        subscriptionRef.set(subscription);
        return emitter;
    }

    private Conversation currentConversation(Long conversationId, Principal principal) {
        Long userId = userRepository.findByUsername(principal.getName())
                .map(User::getId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED));
        return conversationRepository.findById(conversationId)
                .filter(conversation -> conversation.getUserId().equals(userId))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    }

    private void send(SseEmitter emitter, Object data) throws IOException {
        emitter.send(SseEmitter.event().data(data, MediaType.APPLICATION_JSON));
    }
}
