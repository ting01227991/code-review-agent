import { Clock3, RefreshCw } from "lucide-react";
import type { ReviewTaskSummary } from "../types";
import { formatDateTime } from "../utils/reviewHelpers";
import { StatusBadge } from "./StatusBadge";

interface HistoryListProps {
  tasks: ReviewTaskSummary[];
  activeTaskId: string | null;
  onRefresh: () => void;
  onSelectTask: (taskId: string) => void;
}

export function HistoryList({ tasks, activeTaskId, onRefresh, onSelectTask }: HistoryListProps) {
  return (
    <section className="panel history-panel">
      <div className="panel-heading">
        <div>
          <h2>历史任务</h2>
          <p>最近 50 条</p>
        </div>
        <button className="icon-button" type="button" onClick={onRefresh} title="刷新历史">
          <RefreshCw size={18} />
        </button>
      </div>
      {tasks.length === 0 ? (
        <div className="empty-state">暂无历史任务</div>
      ) : (
        <div className="history-list">
          {tasks.map((task) => (
            <button
              className={activeTaskId === task.id ? "history-item active" : "history-item"}
              key={task.id}
              type="button"
              onClick={() => onSelectTask(task.id)}
            >
              <span className="history-main">
                <span>{task.source_url ?? task.source_type}</span>
                <small>{task.id}</small>
              </span>
              <span className="history-side">
                <StatusBadge status={task.status} />
                <span className="history-time">
                  <Clock3 size={14} />
                  {formatDateTime(task.created_at)}
                </span>
              </span>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
