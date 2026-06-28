import { FileUp, Loader2 } from "lucide-react";
import { ChangeEvent, useRef, useState } from "react";

interface FileUploadProps {
  busy: boolean;
  onSubmit: (file: File) => Promise<void>;
}

export function FileUpload({ busy, onSubmit }: FileUploadProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [file, setFile] = useState<File | null>(null);

  function handleChange(event: ChangeEvent<HTMLInputElement>) {
    setFile(event.target.files?.[0] ?? null);
  }

  async function handleUpload() {
    if (!file) {
      inputRef.current?.click();
      return;
    }
    await onSubmit(file);
    if (inputRef.current) {
      inputRef.current.value = "";
    }
    setFile(null);
  }

  return (
    <div className="upload-line">
      <input
        ref={inputRef}
        className="visually-hidden"
        type="file"
        accept=".diff,.patch,.txt"
        onChange={handleChange}
      />
      <button className="secondary-button" type="button" onClick={() => inputRef.current?.click()} disabled={busy}>
        <FileUp size={18} />
        选择 diff
      </button>
      <span className="selected-file">{file?.name ?? "未选择文件"}</span>
      <button className="primary-button" type="button" onClick={handleUpload} disabled={busy || !file}>
        {busy ? <Loader2 className="spin" size={18} /> : <FileUp size={18} />}
        上传审查
      </button>
    </div>
  );
}
