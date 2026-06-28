import type {
  LlmStatus,
  ReviewTaskAccepted,
  ReviewTaskDetail,
  ReviewTaskSummary,
  StreamEventPayload,
} from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8010";

async function parseJsonResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
      message = body.detail ?? message;
    } catch {
      // Keep the status message when the response is not JSON.
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export function getApiBaseUrl(): string {
  return API_BASE_URL.replace(/\/$/, "");
}

export async function createReviewFromUrl(url: string): Promise<ReviewTaskAccepted> {
  const response = await fetch(`${getApiBaseUrl()}/api/review/from-url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  return parseJsonResponse<ReviewTaskAccepted>(response);
}

export async function uploadDiff(file: File): Promise<ReviewTaskAccepted> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${getApiBaseUrl()}/api/review/upload-diff`, {
    method: "POST",
    body: formData,
  });
  return parseJsonResponse<ReviewTaskAccepted>(response);
}

export async function fetchTasks(): Promise<ReviewTaskSummary[]> {
  const response = await fetch(`${getApiBaseUrl()}/api/review/tasks`);
  return parseJsonResponse<ReviewTaskSummary[]>(response);
}

export async function fetchTaskDetail(taskId: string): Promise<ReviewTaskDetail> {
  const response = await fetch(`${getApiBaseUrl()}/api/review/tasks/${taskId}`);
  return parseJsonResponse<ReviewTaskDetail>(response);
}

export async function fetchLlmStatus(probe = false): Promise<LlmStatus> {
  const response = await fetch(`${getApiBaseUrl()}/api/llm/status?probe=${probe ? "true" : "false"}`);
  return parseJsonResponse<LlmStatus>(response);
}

export function openReviewStream(
  taskId: string,
  onEvent: (event: StreamEventPayload) => void,
  onFinal: () => void,
  onError: (message: string) => void,
): EventSource {
  const source = new EventSource(`${getApiBaseUrl()}/api/review/stream/${taskId}`);
  const steps = [
    "planning",
    "fetching_diff",
    "parsing_diff",
    "retrieving_rules",
    "reviewing_code",
    "self_checking",
    "generating_report",
    "final",
  ];

  steps.forEach((step) => {
    source.addEventListener(step, (event) => {
      const payload = JSON.parse((event as MessageEvent).data) as StreamEventPayload;
      onEvent(payload);
      if (step === "final") {
        onFinal();
        source.close();
      }
    });
  });

  source.onerror = () => {
    if (source.readyState === EventSource.CLOSED) {
      return;
    }
    onError("SSE 连接中断，请稍后刷新任务详情。");
  };

  return source;
}
