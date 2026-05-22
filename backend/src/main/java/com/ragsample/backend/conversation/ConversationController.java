package com.ragsample.backend.conversation;

import com.ragsample.backend.user.User;
import com.ragsample.backend.user.UserRepository;
import java.security.Principal;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/conversations")
public class ConversationController {

    private final ConversationRepository conversationRepository;
    private final UserRepository userRepository;

    public ConversationController(
            ConversationRepository conversationRepository,
            UserRepository userRepository) {
        this.conversationRepository = conversationRepository;
        this.userRepository = userRepository;
    }

    @GetMapping
    public List<Conversation> list(Principal principal) {
        return conversationRepository.findByUserIdOrderByCreatedAtDesc(currentUserId(principal));
    }

    @PostMapping
    public Conversation create(
            @RequestBody CreateConversationRequest request, Principal principal) {
        String title = (request.title() == null || request.title().isBlank())
                ? "새 대화"
                : request.title();
        return conversationRepository.save(new Conversation(currentUserId(principal), title));
    }

    private Long currentUserId(Principal principal) {
        return userRepository.findByUsername(principal.getName())
                .map(User::getId)
                .orElseThrow();
    }

    public record CreateConversationRequest(String title) {
    }
}
