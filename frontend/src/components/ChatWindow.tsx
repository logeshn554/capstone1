import { useEffect, useRef } from "react";
import type { Message } from "../types/message";
import { MessageBubble } from "./MessageBubble";

type ChatWindowProps = {
  messages: Message[];
  isSending: boolean;
};

export function ChatWindow({ messages, isSending }: ChatWindowProps) {
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSending]);

  if (messages.length === 0) {
    return (
      <section className="chat-window empty">
        <p>Upload a policy PDF and ask questions grounded in Section 3.2.</p>
      </section>
    );
  }

  return (
    <section className="chat-window">
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}
      {isSending && <div className="typing-indicator">Bot is thinking...</div>}
      <div ref={endRef} />
    </section>
  );
}
