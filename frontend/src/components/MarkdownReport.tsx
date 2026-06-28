import { Check, Copy } from "lucide-react";
import { useMemo, useState } from "react";

interface MarkdownReportProps {
  report: string | null;
}

export function MarkdownReport({ report }: MarkdownReportProps) {
  const [copied, setCopied] = useState(false);
  const lines = useMemo(() => (report ?? "").split("\n"), [report]);

  async function copyReport() {
    if (!report) {
      return;
    }
    await navigator.clipboard.writeText(report);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  }

  return (
    <section className="panel report-panel">
      <div className="panel-heading">
        <div>
          <h2>审查报告</h2>
          <p>Markdown</p>
        </div>
        <button className="icon-button" type="button" onClick={copyReport} disabled={!report} title="复制报告">
          {copied ? <Check size={18} /> : <Copy size={18} />}
        </button>
      </div>
      {!report ? (
        <div className="empty-state">报告生成后显示在这里</div>
      ) : (
        <div className="markdown-body">
          {lines.map((line, index) => renderLine(line, index))}
        </div>
      )}
    </section>
  );
}

function renderLine(line: string, index: number) {
  if (line.startsWith("# ")) {
    return <h1 key={index}>{line.slice(2)}</h1>;
  }
  if (line.startsWith("## ")) {
    return <h2 key={index}>{line.slice(3)}</h2>;
  }
  if (line.startsWith("### ")) {
    return <h3 key={index}>{line.slice(4)}</h3>;
  }
  if (line.startsWith("* ")) {
    return <li key={index}>{line.slice(2)}</li>;
  }
  if (!line.trim()) {
    return <div className="markdown-space" key={index} />;
  }
  return <p key={index}>{line}</p>;
}
