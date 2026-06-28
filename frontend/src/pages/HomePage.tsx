import { Activity, Database, GitPullRequestArrow } from "lucide-react";
import { FileUpload } from "../components/FileUpload";
import { HistoryList } from "../components/HistoryList";
import { UrlInput } from "../components/UrlInput";
import type { ReviewTaskSummary } from "../types";

interface HomePageProps {
  busy: boolean;
  tasks: ReviewTaskSummary[];
  activeTaskId: string | null;
  onSubmitUrl: (url: string) => Promise<void>;
  onUploadDiff: (file: File) => Promise<void>;
  onRefreshTasks: () => void;
  onSelectTask: (taskId: string) => void;
}

export function HomePage({
  busy,
  tasks,
  activeTaskId,
  onSubmitUrl,
  onUploadDiff,
  onRefreshTasks,
  onSelectTask,
}: HomePageProps) {
  return (
    <div className="workspace-grid">
      <section className="hero-band">
        <div>
          <h1>CodeReview Agent 智能代码审查助手</h1>
          <p>PR / MR / diff 审查工作台</p>
        </div>
        <div className="metric-strip">
          <span>
            <GitPullRequestArrow size={18} />
            URL
          </span>
          <span>
            <Activity size={18} />
            SSE
          </span>
          <span>
            <Database size={18} />
            SQLite
          </span>
        </div>
      </section>

      <section className="panel input-panel">
        <div className="panel-heading">
          <div>
            <h2>新建审查</h2>
            <p>后端：http://127.0.0.1:8010</p>
          </div>
        </div>
        <div className="input-stack">
          <UrlInput busy={busy} onSubmit={onSubmitUrl} />
          <div className="divider">或</div>
          <FileUpload busy={busy} onSubmit={onUploadDiff} />
        </div>
      </section>

      <HistoryList
        tasks={tasks}
        activeTaskId={activeTaskId}
        onRefresh={onRefreshTasks}
        onSelectTask={onSelectTask}
      />
    </div>
  );
}
