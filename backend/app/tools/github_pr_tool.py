import re
from dataclasses import dataclass
from typing import Optional

from app.config import get_settings


GITHUB_PR_RE = re.compile(r"^https://github\.com/(?P<owner>[^/]+)/(?P<repo>[^/]+)/pull/(?P<number>\d+)/?$")


@dataclass
class GitHubPrRef:
    owner: str
    repo: str
    pull_number: int


def parse_github_pr_url(url: str) -> GitHubPrRef:
    match = GITHUB_PR_RE.match(url)
    if not match:
        raise ValueError("Invalid GitHub Pull Request URL.")
    return GitHubPrRef(
        owner=match.group("owner"),
        repo=match.group("repo"),
        pull_number=int(match.group("number")),
    )


def fetch_github_pr_diff(url: str, token: Optional[str] = None) -> str:
    import httpx

    settings = get_settings()
    ref = parse_github_pr_url(url)
    api_url = "https://api.github.com/repos/%s/%s/pulls/%s" % (ref.owner, ref.repo, ref.pull_number)
    headers = {"Accept": "application/vnd.github.v3.diff"}
    auth_token = token if token is not None else settings.github_token
    if auth_token:
        headers["Authorization"] = "Bearer %s" % auth_token
    response = httpx.get(api_url, headers=headers, timeout=60)
    response.raise_for_status()
    return response.text
