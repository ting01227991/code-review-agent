from dataclasses import dataclass
from typing import Optional


@dataclass
class ReviewIssueDraft:
    filename: str
    line_number: Optional[int]
    severity: str
    issue_type: str
    description: str
    suggestion: str
    confidence: str
    related_code: str = ""
    rule_reference: str = ""


def issue_to_dict(issue: ReviewIssueDraft) -> dict:
    return {
        "filename": issue.filename,
        "line_number": issue.line_number,
        "severity": issue.severity,
        "issue_type": issue.issue_type,
        "description": issue.description,
        "suggestion": issue.suggestion,
        "confidence": issue.confidence,
        "related_code": issue.related_code,
        "rule_reference": issue.rule_reference,
    }
