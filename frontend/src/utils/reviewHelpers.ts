import type { ReviewIssue, Severity, TaskStatus } from "../types";

const stepLabels: Record<string, string> = {
  planning: "正在分析输入",
  fetching_diff: "正在拉取 Diff",
  parsing_diff: "正在解析代码变更",
  retrieving_rules: "正在检索代码规范",
  reviewing_code: "正在进行代码审查",
  self_checking: "正在二次复核",
  generating_report: "正在生成报告",
  final: "审查完成",
};

const statusLabels: Record<string, string> = {
  pending: "等待中",
  queued: "排队中",
  running: "执行中",
  completed: "已完成",
  failed: "失败",
};

const severityRank: Record<Severity, number> = {
  High: 0,
  Medium: 1,
  Low: 2,
};

export function getStepLabel(step: string): string {
  return stepLabels[step] ?? step;
}

export function summarizeTaskStatus(status: TaskStatus): string {
  return statusLabels[status] ?? "未知状态";
}

export function getLlmStatusLabel(mode: string, connectionStatus: string): string {
  if (mode === "mock") {
    return "Mock 模式";
  }
  if (connectionStatus === "connected") {
    return "API 调用成功";
  }
  if (connectionStatus === "error") {
    return "API 调用失败";
  }
  return "API 已配置";
}

export function normalizeSeverity(severity: string | undefined | null): Severity {
  if (severity === "High" || severity === "Medium" || severity === "Low") {
    return severity;
  }
  return "Low";
}

export function orderIssuesBySeverity<T extends Pick<ReviewIssue, "severity">>(issues: T[]): T[] {
  return [...issues].sort((left, right) => {
    const leftSeverity = normalizeSeverity(left.severity);
    const rightSeverity = normalizeSeverity(right.severity);
    return severityRank[leftSeverity] - severityRank[rightSeverity];
  });
}

export function formatDateTime(value: string | null | undefined): string {
  if (!value) {
    return "-";
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(date);
}
