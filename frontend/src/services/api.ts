import type { ChatMode, ConversationSummary, Message } from "../types/message";

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

type ChatResponse = {
  answer: string;
  citations: string[];
  timestamp: string;
};

export async function sendMessage(input: {
  message: string;
  chat_mode: ChatMode;
  user_id: string;
  conversation_id: string;
}): Promise<ChatResponse> {
  const response = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new Error(`Chat request failed: ${response.status}`);
  }

  return response.json();
}

export async function uploadPdf(file: File): Promise<{ status: string; chunks: number }> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${BASE_URL}/upload-pdf`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Upload failed: ${response.status}`);
  }

  return response.json();
}

export async function fetchChatHistory(userId: string): Promise<ConversationSummary[]> {
  const response = await fetch(`${BASE_URL}/chat-history/${encodeURIComponent(userId)}`);
  if (!response.ok) {
    throw new Error(`History request failed: ${response.status}`);
  }
  return response.json();
}

export async function fetchConversationMessages(
  userId: string,
  conversationId: string
): Promise<Message[]> {
  const response = await fetch(
    `${BASE_URL}/conversation/${encodeURIComponent(userId)}/${encodeURIComponent(conversationId)}`
  );
  if (!response.ok) {
    throw new Error(`Conversation request failed: ${response.status}`);
  }
  const data = await response.json();
  // Map _id to id for compatibility
  return data.map((msg: any) => ({
    ...msg,
    id: msg.id || msg._id,
  }));
}

export async function fetchPrivateChat(userId: string): Promise<Message[]> {
  const response = await fetch(`${BASE_URL}/private-chat/${encodeURIComponent(userId)}`);
  if (!response.ok) {
    throw new Error(`Private chat request failed: ${response.status}`);
  }
  return response.json();
}
