import type { ChatMode } from "../types/message";

type ModeToggleProps = {
  mode: ChatMode;
  onChange: (mode: ChatMode) => void;
};

export function ModeToggle({ mode, onChange }: ModeToggleProps) {
  return (
    <div className="mode-toggle">
      <button
        className={mode === "normal" ? "active" : ""}
        onClick={() => onChange("normal")}
        type="button"
      >
        Normal
      </button>
      <button
        className={mode === "private" ? "active" : ""}
        onClick={() => onChange("private")}
        type="button"
      >
        Private
      </button>
    </div>
  );
}
