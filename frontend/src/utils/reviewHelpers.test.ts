import { describe, expect, it } from "vitest";
import {
  getStepLabel,
  normalizeSeverity,
  orderIssuesBySeverity,
  summarizeTaskStatus,
} from "./reviewHelpers";

describe("review helpers", () => {
  it("maps backend SSE steps to readable Chinese labels", () => {
    expect(getStepLabel("planning")).toBe("正在分析输入");
    expect(getStepLabel("fetching_diff")).toBe("正在拉取 Diff");
    expect(getStepLabel("final")).toBe("审查完成");
  });

  it("normalizes unknown severity values to Low", () => {
    expect(normalizeSeverity("High")).toBe("High");
    expect(normalizeSeverity("Critical")).toBe("Low");
  });

  it("orders issues by High, Medium, then Low", () => {
    const issues = orderIssuesBySeverity([
      { id: 1, severity: "Low", filename: "a.py", line_number: 1 },
      { id: 2, severity: "High", filename: "b.py", line_number: 2 },
      { id: 3, severity: "Medium", filename: "c.py", line_number: 3 },
    ]);

    expect(issues.map((issue) => issue.severity)).toEqual(["High", "Medium", "Low"]);
  });

  it("summarizes task status for the dashboard", () => {
    expect(summarizeTaskStatus("queued")).toBe("排队中");
    expect(summarizeTaskStatus("completed")).toBe("已完成");
    expect(summarizeTaskStatus("unknown")).toBe("未知状态");
  });
});
