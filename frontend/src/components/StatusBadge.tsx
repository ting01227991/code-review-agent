import { summarizeTaskStatus } from "../utils/reviewHelpers";

interface StatusBadgeProps {
  status: string;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return <span className={`status-badge status-${status}`}>{summarizeTaskStatus(status)}</span>;
}
