import { useState } from "react";

type ChatInputProps = {
  onSend: (message: string) => Promise<void>;
  onUpload: (file: File) => Promise<void>;
  disabled?: boolean;
};

export function ChatInput({ onSend, onUpload, disabled = false }: ChatInputProps) {
  const [message, setMessage] = useState("");

  async function submit() {
    const trimmed = message.trim();
    if (!trimmed || disabled) {
      return;
    }
    await onSend(trimmed);
    setMessage("");
  }

  async function handleUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    await onUpload(file);
    event.target.value = "";
  }

  return (
    <section className="chat-input-bar">
      <textarea
        value={message}
        onChange={(event) => setMessage(event.target.value)}
        placeholder="Ask about Section 3.2 loan policy"
        onKeyDown={(event) => {
          if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            void submit();
          }
        }}
        disabled={disabled}
      />
      <label className="upload-button">
        Upload PDF
        <input type="file" accept="application/pdf" onChange={handleUpload} disabled={disabled} />
      </label>
      <button type="button" onClick={() => void submit()} disabled={disabled || !message.trim()}>
        Send
      </button>
    </section>
  );
}
