import type { Message } from "../types/message";

type MessageBubbleProps = {
  message: Message;
};

export function MessageBubble({ message }: MessageBubbleProps) {
  return (
    <div className={`message-bubble ${message.role}`}>
      <p>{message.content}</p>
      <time>{new Date(message.timestamp).toLocaleTimeString()}</time>
    </div>
  );
}
