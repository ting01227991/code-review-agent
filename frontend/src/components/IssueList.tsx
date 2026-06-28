import { AlertTriangle, ShieldAlert } from "lucide-react";
import { useMemo, useState } from "react";
import type { ReviewIssue, Severity } from "../types";
import { normalizeSeverity, orderIssuesBySeverity } from "../utils/reviewHelpers";

const filters: Array<"All" | Severity> = ["All", "High", "Medium", "Low"];

interface IssueListProps {
  issues: ReviewIssue[];
}

export function IssueList({ issues }: IssueListProps) {
  const [filter, setFilter] = useState<"All" | Severity>("All");
  const filteredIssues = useMemo(() => {
    const ordered = orderIssuesBySeverity(issues);
    if (filter === "All") {
      return ordered;
    }
    return ordered.filter((issue) => normalizeSeverity(issue.severity) === filter);
  }, [filter, issues]);

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>问题列表</h2>
          <p>{issues.length} 条审查意见</p>
        </div>
        <div className="segmented">
          {filters.map((item) => (
            <button
              className={filter === item ? "segment active" : "segment"}
              key={item}
              type="button"
              onClick={() => setFilter(item)}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      {filteredIssues.length === 0 ? (
        <div className="empty-state">当前筛选条件下没有问题</div>
      ) : (
        <div className="issue-list">
          {filteredIssues.map((issue, index) => {
            const severity = normalizeSeverity(issue.severity);
            return (
              <article className={`issue-card severity-${severity}`} key={`${issue.filename}-${issue.line_number}-${index}`}>
                <div className="issue-top">
                  <span className="severity-label">
                    {severity === "High" ? <ShieldAlert size={16} /> : <AlertTriangle size={16} />}
                    {severity}
                  </span>
                  <span className="issue-location">
                    {issue.filename}:{issue.line_number ?? "-"}
                  </span>
                </div>
                <h3>{issue.issue_type ?? "General"}</h3>
                <p>{issue.description}</p>
                {issue.related_code ? <code>{issue.related_code}</code> : null}
                <div className="issue-suggestion">{issue.suggestion}</div>
                <div className="issue-meta">
                  <span>置信度：{issue.confidence ?? "-"}</span>
                  <span>规范：{issue.rule_reference ?? "内置规范"}</span>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
