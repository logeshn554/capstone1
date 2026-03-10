import { useEffect, useMemo, useState } from "react";
import { ChatHistory } from "../components/ChatHistory";
import { ChatInput } from "../components/ChatInput";
import { ChatWindow } from "../components/ChatWindow";
import { ModeToggle } from "../components/ModeToggle";
import {
  fetchChatHistory,
  fetchConversationMessages,
  fetchPrivateChat,
  sendMessage,
  uploadPdf,
} from "../services/api";
import type { ChatMode, ConversationSummary, Message } from "../types/message";
import "../styles/chat.css";
import "../styles/sidebar.css";

const DEFAULT_USER_ID = "101";

function makeMessage(role: "user" | "bot", content: string): Message {
  return {
    id: crypto.randomUUID(),
    role,
    content,
    timestamp: new Date().toISOString(),
  };
}

export function ChatPage() {
  const [mode, setMode] = useState<ChatMode>("normal");
  const [messages, setMessages] = useState<Message[]>([]);
  const [isSending, setIsSending] = useState(false);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState(() => crypto.randomUUID());
  const [isLoadingConversation, setIsLoadingConversation] = useState(false);
  const [error, setError] = useState<string>("");

  const inputDisabled = useMemo(() => isSending || isLoadingConversation, [isSending, isLoadingConversation]);

  // Load conversation history on mount
  useEffect(() => {
    async function loadHistory() {
      try {
        const data = await fetchChatHistory(DEFAULT_USER_ID);
        setConversations(data);
      } catch {
        setConversations([]);
      }
    }
    void loadHistory();
  }, []);

  // Load messages when selecting a conversation (normal mode)
  useEffect(() => {
    async function loadConversationMessages() {
      if (mode !== "normal") {
        setMessages([]);
        return;
      }

      setIsLoadingConversation(true);
      try {
        const data = await fetchConversationMessages(DEFAULT_USER_ID, activeConversationId);
        setMessages(data);
      } catch {
        setMessages([]);
      } finally {
        setIsLoadingConversation(false);
      }
    }
    void loadConversationMessages();
  }, [mode, activeConversationId]);

  // Load private chat messages when switching to private mode
  useEffect(() => {
    async function loadPrivateMessages() {
      if (mode !== "private") {
        return;
      }

      try {
        const data = await fetchPrivateChat(DEFAULT_USER_ID);
        setMessages(data);
      } catch {
        setMessages([]);
      }
    }
    void loadPrivateMessages();
  }, [mode]);

  function handleNewChat() {
    const newId = crypto.randomUUID();
    setActiveConversationId(newId);
    setMessages([]);
  }

  async function handleSend(content: string) {
    setError("");
    const userMessage = makeMessage("user", content);
    setMessages((prev) => [...prev, userMessage]);
    setIsSending(true);

    try {
      const response = await sendMessage({
        message: content,
        chat_mode: mode,
        user_id: DEFAULT_USER_ID,
        conversation_id: activeConversationId,
      });

      const botMessage = makeMessage("bot", response.answer);
      botMessage.timestamp = response.timestamp;
      setMessages((prev) => [...prev, botMessage]);
    } catch {
      setError("Failed to send message. Please try again.");
      setMessages((prev) => [
        ...prev,
        makeMessage("bot", "An error occurred while contacting the backend."),
      ]);
    } finally {
      setIsSending(false);
    }
  }

  async function handleUpload(file: File) {
    setError("");
    try {
      const result = await uploadPdf(file);
      setMessages((prev) => [
        ...prev,
        makeMessage("bot", `PDF processed successfully. Indexed ${result.chunks} chunks.`),
      ]);
    } catch {
      setError("PDF upload failed.");
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <h1>Loan Chatbot</h1>
        <ModeToggle mode={mode} onChange={setMode} />
        <button className="new-chat-button" onClick={handleNewChat} disabled={inputDisabled}>
          + New Chat
        </button>
        {mode === "normal" && (
          <ChatHistory
            conversations={conversations}
            activeConversationId={activeConversationId}
            onSelect={setActiveConversationId}
          />
        )}
      </aside>

      <section className="chat-area">
        {error && <div className="error-banner">{error}</div>}
        <ChatWindow messages={messages} isSending={isSending} />
        <ChatInput onSend={handleSend} onUpload={handleUpload} disabled={inputDisabled} />
      </section>
    </main>
  );
}
