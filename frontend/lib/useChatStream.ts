import { useState } from "react";
import { getToken } from "@/lib/auth";

export interface ChatMessage {
  role: "user" | "assistant";
  tokens: string[];
}

export function useChatStream(conversationId: number | null) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [streaming, setStreaming] = useState(false);

  async function send(text: string) {
    if (!conversationId || streaming) {
      return;
    }
    setMessages((prev) => [
      ...prev,
      { role: "user", tokens: [text] },
      { role: "assistant", tokens: [] },
    ]);
    setStreaming(true);

    const appendToken = (token: string) => {
      setMessages((prev) => {
        const next = [...prev];
        const last = next[next.length - 1];
        next[next.length - 1] = {
          role: "assistant",
          tokens: [...last.tokens, token],
        };
        return next;
      });
    };

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${getToken()}`,
        },
        body: JSON.stringify({ conversationId, message: text }),
      });
      if (!res.body) {
        return;
      }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          break;
        }
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split("\n\n");
        buffer = events.pop() ?? "";
        for (const event of events) {
          const line = event.trim();
          if (!line.startsWith("data:")) {
            continue;
          }
          const payload = JSON.parse(line.slice(5).trim());
          if (typeof payload.token === "string") {
            appendToken(payload.token);
          }
        }
      }
    } finally {
      setStreaming(false);
    }
  }

  return { messages, streaming, send };
}
