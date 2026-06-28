from typing import List, Optional

from app.schemas.diff import DiffFile
from app.schemas.review import ReviewIssueDraft
from app.services.report_writer import build_markdown_report


class WriterAgent:
    def write(
        self,
        source: str,
        source_url: Optional[str],
        diff_files: List[DiffFile],
        issues: List[ReviewIssueDraft],
    ) -> str:
        return build_markdown_report(source=source, source_url=source_url, diff_files=diff_files, issues=issues)
