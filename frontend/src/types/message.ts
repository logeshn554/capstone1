export type ChatMode = "normal" | "private";

export type Message = {
  id: string;
  role: "user" | "bot";
  content: string;
  timestamp: string;
};

export type ConversationSummary = {
  conversation_id: string;
  preview: string;
  updated_at: string;
};
