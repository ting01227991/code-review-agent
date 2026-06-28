import { IssueList } from "../components/IssueList";
import { MarkdownReport } from "../components/MarkdownReport";
import type { ReviewTaskDetail } from "../types";

interface ReviewResultPageProps {
  task: ReviewTaskDetail | null;
}

export function ReviewResultPage({ task }: ReviewResultPageProps) {
  return (
    <div className="result-grid">
      <MarkdownReport report={task?.report ?? null} />
      <IssueList issues={task?.issues ?? []} />
    </div>
  );
}
