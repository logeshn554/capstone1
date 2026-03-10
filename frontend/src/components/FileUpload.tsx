import { useRef } from "react";

type FileUploadProps = {
  onUpload: (file: File) => Promise<void>;
  disabled?: boolean;
};

export function FileUpload({ onUpload, disabled = false }: FileUploadProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);

  async function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    await onUpload(file);
    event.target.value = "";
  }

  return (
    <div className="file-upload">
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf"
        onChange={handleChange}
        disabled={disabled}
      />
    </div>
  );
}
