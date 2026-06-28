import { Bot, CheckCircle2, Loader2, RefreshCw, XCircle } from "lucide-react";
import type { LlmStatus } from "../types";
import { getLlmStatusLabel } from "../utils/reviewHelpers";

interface LlmStatusCardProps {
  status: LlmStatus | null;
  loading: boolean;
  onRefresh: () => void;
  onProbe: () => void;
}

export function LlmStatusCard({ status, loading, onRefresh, onProbe }: LlmStatusCardProps) {
  const label = status ? getLlmStatusLabel(status.mode, status.connection_status) : "读取中";

  return (
    <section className={`llm-status-card llm-${status?.connection_status ?? "loading"}`}>
      <div className="llm-status-main">
        <span className="llm-icon">{renderIcon(status?.connection_status, loading)}</span>
        <span>
          <strong>{label}</strong>
          <small>{status?.probe_message ?? "正在读取大模型配置"}</small>
        </span>
      </div>
      <div className="llm-status-meta">
        <span>{status?.provider ?? "-"}</span>
        <span>{status?.model ?? "-"}</span>
        <span>{status?.base_url ?? "-"}</span>
      </div>
      <div className="llm-status-actions">
        <button className="secondary-button compact-button" type="button" onClick={onRefresh} disabled={loading}>
          <RefreshCw size={16} />
          刷新
        </button>
        <button className="primary-button compact-button" type="button" onClick={onProbe} disabled={loading || status?.mode === "mock"}>
          测试连接
        </button>
      </div>
    </section>
  );
}

function renderIcon(status: string | undefined, loading: boolean) {
  if (loading) {
    return <Loader2 className="spin" size={18} />;
  }
  if (status === "connected") {
    return <CheckCircle2 size={18} />;
  }
  if (status === "error") {
    return <XCircle size={18} />;
  }
  return <Bot size={18} />;
}
