import type { ConversationSummary } from "../types/message";

type ChatHistoryProps = {
  conversations: ConversationSummary[];
  activeConversationId: string;
  onSelect: (conversationId: string) => void;
};

export function ChatHistory({
  conversations,
  activeConversationId,
  onSelect,
}: ChatHistoryProps) {
  return (
    <div className="history-panel">
      <h2>Chat History</h2>
      <ul>
        {conversations.map((item) => (
          <li key={item.conversation_id}>
            <button
              type="button"
              className={item.conversation_id === activeConversationId ? "active" : ""}
              onClick={() => onSelect(item.conversation_id)}
              title={item.preview}
            >
              <span>{item.preview || "Empty conversation"}</span>
              <small>{new Date(item.updated_at).toLocaleString()}</small>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
