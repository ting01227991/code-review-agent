from typing import List

from app.schemas.review import ReviewIssueDraft


SEVERITIES = {"High", "Medium", "Low"}
CONFIDENCES = {"high", "medium", "low"}


class ReviewerAgent:
    def self_check(self, issues: List[ReviewIssueDraft]) -> List[ReviewIssueDraft]:
        checked = []
        for issue in issues:
            if not issue.filename or not issue.description or not issue.suggestion:
                continue
            issue.severity = issue.severity if issue.severity in SEVERITIES else "Low"
            issue.confidence = issue.confidence if issue.confidence in CONFIDENCES else "low"
            vague = issue.description.strip() in {"建议优化代码质量", "代码需要优化", "Improve code quality"}
            if vague:
                continue
            if issue.line_number is None:
                issue.confidence = "low"
            checked.append(issue)
        return checked
