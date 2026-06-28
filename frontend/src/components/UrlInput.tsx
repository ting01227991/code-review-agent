import { Link, Loader2 } from "lucide-react";
import { FormEvent, useState } from "react";

interface UrlInputProps {
  busy: boolean;
  onSubmit: (url: string) => Promise<void>;
}

export function UrlInput({ busy, onSubmit }: UrlInputProps) {
  const [url, setUrl] = useState("");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!url.trim()) {
      return;
    }
    await onSubmit(url.trim());
  }

  return (
    <form className="input-row" onSubmit={handleSubmit}>
      <label className="field">
        <span>PR / MR 链接</span>
        <input
          type="url"
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          placeholder="https://github.com/owner/repo/pull/123"
        />
      </label>
      <button className="primary-button" type="submit" disabled={busy || !url.trim()}>
        {busy ? <Loader2 className="spin" size={18} /> : <Link size={18} />}
        开始审查
      </button>
    </form>
  );
}
