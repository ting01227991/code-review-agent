import re
from dataclasses import dataclass
from typing import Optional


GITHUB_PR_RE = re.compile(r"^https://github\.com/[^/]+/[^/]+/pull/\d+/?$")
GITLAB_MR_RE = re.compile(r"^https://[^/]+/.+/-/merge_requests/\d+/?$")


@dataclass
class ReviewPlan:
    source_type: str
    tool_name: str
    source_url: Optional[str]
    description: str


class PlannerAgent:
    def plan_from_url(self, url: str) -> ReviewPlan:
        if GITHUB_PR_RE.match(url):
            return ReviewPlan("github_pr", "github_pr_tool", url, "Fetch GitHub Pull Request diff and review it.")
        if GITLAB_MR_RE.match(url):
            return ReviewPlan("gitlab_mr", "gitlab_mr_tool", url, "Fetch GitLab Merge Request diff and review it.")
        raise ValueError("URL must be a GitHub Pull Request or GitLab Merge Request URL.")

    def plan_local_diff(self) -> ReviewPlan:
        return ReviewPlan("local_diff", "local_diff_tool", None, "Parse uploaded local diff and review it.")
