from app.tools.github_pr_tool import fetch_github_pr_diff
from app.tools.gitlab_mr_tool import fetch_gitlab_mr_diff


class ToolExecutor:
    def fetch_url_diff(self, source_type: str, url: str) -> str:
        if source_type == "github_pr":
            return fetch_github_pr_diff(url)
        if source_type == "gitlab_mr":
            return fetch_gitlab_mr_diff(url)
        raise ValueError("Unsupported source type: %s" % source_type)
