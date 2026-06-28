from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ChangedLine:
    line_number: Optional[int]
    change_type: str
    content: str


@dataclass
class DiffHunk:
    old_start: int
    old_lines: int
    new_start: int
    new_lines: int
    changed_lines: List[ChangedLine] = field(default_factory=list)


@dataclass
class DiffFile:
    filename: str
    language: str
    additions: int = 0
    deletions: int = 0
    hunks: List[DiffHunk] = field(default_factory=list)


def diff_file_to_dict(diff_file: DiffFile) -> dict:
    return {
        "filename": diff_file.filename,
        "language": diff_file.language,
        "additions": diff_file.additions,
        "deletions": diff_file.deletions,
        "hunks": [
            {
                "old_start": hunk.old_start,
                "old_lines": hunk.old_lines,
                "new_start": hunk.new_start,
                "new_lines": hunk.new_lines,
                "changed_lines": [
                    {
                        "line_number": line.line_number,
                        "change_type": line.change_type,
                        "content": line.content,
                    }
                    for line in hunk.changed_lines
                ],
            }
            for hunk in diff_file.hunks
        ],
    }
