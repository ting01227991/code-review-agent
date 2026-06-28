import { Radio } from "lucide-react";
import { StepTimeline } from "../components/StepTimeline";
import { StatusBadge } from "../components/StatusBadge";
import type { ReviewLog, ReviewTaskDetail } from "../types";

interface ReviewProgressPageProps {
  taskId: string | null;
  task: ReviewTaskDetail | null;
  streamLogs: ReviewLog[];
  streamState: string;
}

export function ReviewProgressPage({ taskId, task, streamLogs, streamState }: ReviewProgressPageProps) {
  const logs = streamLogs.length > 0 ? streamLogs : task?.logs ?? [];

  return (
    <section className="panel process-panel">
      <div className="panel-heading">
        <div>
          <h2>执行过程</h2>
          <p>{taskId ?? "未选择任务"}</p>
        </div>
        <div className="stream-state">
          <Radio size={16} />
          {streamState}
          {task ? <StatusBadge status={task.status} /> : null}
        </div>
      </div>
      {taskId ? (
        <StepTimeline logs={logs} status={task?.status} />
      ) : (
        <div className="empty-state">创建或选择任务后显示执行过程</div>
      )}
    </section>
  );
}
