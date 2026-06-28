import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import quote

from app.config import get_settings


GITLAB_MR_RE = re.compile(r"^https://(?P<host>[^/]+)/(?P<project>.+)/-/merge_requests/(?P<iid>\d+)/?$")


@dataclass
class GitLabMrRef:
    host: str
    project_path: str
    merge_request_iid: int


def parse_gitlab_mr_url(url: str) -> GitLabMrRef:
    match = GITLAB_MR_RE.match(url)
    if not match:
        raise ValueError("Invalid GitLab Merge Request URL.")
    return GitLabMrRef(
        host=match.group("host"),
        project_path=match.group("project"),
        merge_request_iid=int(match.group("iid")),
    )


def fetch_gitlab_mr_diff(url: str, token: Optional[str] = None) -> str:
    import httpx

    settings = get_settings()
    ref = parse_gitlab_mr_url(url)
    project = quote(ref.project_path, safe="")
    api_url = "https://%s/api/v4/projects/%s/merge_requests/%s/changes" % (
        ref.host,
        project,
        ref.merge_request_iid,
    )
    headers = {}
    auth_token = token if token is not None else settings.gitlab_token
    if auth_token:
        headers["PRIVATE-TOKEN"] = auth_token
    response = httpx.get(api_url, headers=headers, timeout=60)
    response.raise_for_status()
    payload = response.json()
    return _changes_to_unified_diff(payload.get("changes", []))


def _changes_to_unified_diff(changes: list) -> str:
    parts = []
    for change in changes:
        old_path = change.get("old_path") or change.get("new_path") or "unknown"
        new_path = change.get("new_path") or old_path
        parts.append("diff --git a/%s b/%s" % (old_path, new_path))
        parts.append("--- a/%s" % old_path if not change.get("new_file") else "--- /dev/null")
        parts.append("+++ b/%s" % new_path if not change.get("deleted_file") else "+++ /dev/null")
        parts.append(change.get("diff") or "")
    return "\n".join(parts)
