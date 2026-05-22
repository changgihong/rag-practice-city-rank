"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { getToken } from "@/lib/auth";
import { useChatStream } from "@/lib/useChatStream";

export default function ChatPage() {
  const router = useRouter();
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [input, setInput] = useState("");
  const { messages, streaming, send } = useChatStream(conversationId);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      router.push("/login");
      return;
    }
    fetch("/api/conversations", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ title: "새 대화" }),
    })
      .then((res) => res.json())
      .then((data) => setConversationId(data.id));
  }, [router]);

  function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    const text = input.trim();
    if (!text) {
      return;
    }
    setInput("");
    send(text);
  }

  return (
    <main className="mx-auto flex h-screen w-full max-w-2xl flex-col p-4">
      <h1 className="mb-4 text-lg font-semibold">도시 리포트 RAG 챗봇</h1>

      <div className="flex-1 space-y-3 overflow-y-auto">
        {messages.map((message, index) => {
          const isAssistant = message.role === "assistant";
          const isLoading = isAssistant && message.tokens.length === 0;
          return (
            <div
              key={index}
              className={message.role === "user" ? "text-right" : "text-left"}
            >
              <span
                className={
                  "rounded-xl px-3 py-2 text-sm " +
                  (isLoading
                    ? "inline-flex items-center gap-2 text-muted-foreground "
                    : "inline-block whitespace-pre-wrap ") +
                  (message.role === "user"
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted")
                }
              >
                {isLoading ? (
                  <>
                    답변 중
                    <span className="typing-dots">
                      <span className="typing-dot" />
                      <span className="typing-dot" />
                      <span className="typing-dot" />
                    </span>
                  </>
                ) : isAssistant ? (
                  message.tokens.map((token, i) => (
                    <span key={i} className="token">
                      {token}
                    </span>
                  ))
                ) : (
                  message.tokens.join("")
                )}
              </span>
            </div>
          );
        })}
      </div>

      <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
        <Input
          placeholder="도시 경쟁력에 대해 물어보세요"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={!conversationId || streaming}
        />
        <Button type="submit" disabled={!conversationId || streaming}>
          전송
        </Button>
      </form>
    </main>
  );
}
