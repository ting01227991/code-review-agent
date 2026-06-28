import { CheckCircle2, Circle, Loader2, XCircle } from "lucide-react";
import type { ReviewLog } from "../types";
import { formatDateTime, getStepLabel } from "../utils/reviewHelpers";

const orderedSteps = [
  "planning",
  "fetching_diff",
  "parsing_diff",
  "retrieving_rules",
  "reviewing_code",
  "self_checking",
  "generating_report",
  "final",
];

interface StepTimelineProps {
  logs: ReviewLog[];
  status?: string;
}

export function StepTimeline({ logs, status }: StepTimelineProps) {
  const seenSteps = new Set(logs.map((log) => log.step));
  const activeStep = logs[logs.length - 1]?.step;

  return (
    <ol className="timeline">
      {orderedSteps.map((step) => {
        const log = logs.find((item) => item.step === step);
        const isDone = seenSteps.has(step);
        const isActive = activeStep === step && status !== "completed" && status !== "failed";
        const failed = status === "failed" && step === activeStep;

        return (
          <li className={`timeline-item ${isDone ? "is-done" : ""} ${isActive ? "is-active" : ""}`} key={step}>
            <span className="timeline-icon">
              {failed ? <XCircle size={18} /> : isActive ? <Loader2 className="spin" size={18} /> : isDone ? <CheckCircle2 size={18} /> : <Circle size={18} />}
            </span>
            <span className="timeline-body">
              <span className="timeline-title">{getStepLabel(step)}</span>
              <span className="timeline-message">{log?.message ?? "等待执行"}</span>
            </span>
            <span className="timeline-time">{formatDateTime(log?.created_at)}</span>
          </li>
        );
      })}
    </ol>
  );
}
