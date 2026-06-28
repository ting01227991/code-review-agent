export type Severity = "High" | "Medium" | "Low";

export type TaskStatus = "pending" | "queued" | "running" | "completed" | "failed" | string;

export interface ReviewTaskAccepted {
  task_id: string;
  status: TaskStatus;
  stream_url: string;
  detail_url: string;
  message?: string;
}

export interface ReviewTaskSummary {
  id: string;
  source_type: string;
  source_url: string | null;
  status: TaskStatus;
  created_at: string;
  finished_at: string | null;
}

export interface ReviewIssue {
  id?: number;
  filename: string;
  line_number: number | null;
  severity: Severity | string;
  issue_type?: string;
  description?: string;
  suggestion?: string;
  confidence?: string;
  related_code?: string;
  rule_reference?: string;
}

export interface ReviewLog {
  id?: number;
  step: string;
  message: string;
  created_at: string;
}

export interface ReviewTaskDetail extends ReviewTaskSummary {
  report: string | null;
  issues: ReviewIssue[];
  logs: ReviewLog[];
}

export interface StreamEventPayload {
  step: string;
  message: string;
  created_at: string;
}

export type LlmMode = "mock" | "api";
export type LlmConnectionStatus = "mock" | "not_tested" | "connected" | "error";

export interface LlmStatus {
  mode: LlmMode;
  connection_status: LlmConnectionStatus;
  provider: string;
  model: string;
  base_url: string;
  endpoint_url: string;
  api_key_configured: boolean;
  probe_message: string;
}
