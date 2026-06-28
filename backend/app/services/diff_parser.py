import re
from pathlib import PurePosixPath
from typing import List, Optional

from app.schemas.diff import ChangedLine, DiffFile, DiffHunk


HUNK_RE = re.compile(r"^@@ -(?P<old_start>\d+)(?:,(?P<old_lines>\d+))? \+(?P<new_start>\d+)(?:,(?P<new_lines>\d+))? @@")


LANGUAGE_BY_EXTENSION = {
    ".py": "python",
    ".java": "java",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".sql": "sql",
    ".go": "go",
    ".rs": "rust",
    ".php": "php",
    ".rb": "ruby",
    ".cs": "csharp",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".c": "c",
    ".h": "c",
    ".md": "markdown",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
}


def language_from_filename(filename: str) -> str:
    suffix = PurePosixPath(filename).suffix.lower()
    return LANGUAGE_BY_EXTENSION.get(suffix, "unknown")


def _clean_diff_path(path: str) -> str:
    path = path.strip()
    if path == "/dev/null":
        return path
    if path.startswith("a/") or path.startswith("b/"):
        return path[2:]
    return path


def _filename_from_git_header(line: str) -> Optional[str]:
    parts = line.split()
    if len(parts) >= 4:
        right = _clean_diff_path(parts[3])
        if right != "/dev/null":
            return right
        return _clean_diff_path(parts[2])
    return None


def parse_unified_diff(diff_text: str) -> List[DiffFile]:
    files: List[DiffFile] = []
    current_file: Optional[DiffFile] = None
    current_hunk: Optional[DiffHunk] = None
    old_line = 0
    new_line = 0

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            filename = _filename_from_git_header(raw_line) or "unknown"
            current_file = DiffFile(filename=filename, language=language_from_filename(filename))
            files.append(current_file)
            current_hunk = None
            continue

        if raw_line.startswith("+++ "):
            filename = _clean_diff_path(raw_line[4:])
            if filename != "/dev/null":
                if current_file is None:
                    current_file = DiffFile(filename=filename, language=language_from_filename(filename))
                    files.append(current_file)
                else:
                    current_file.filename = filename
                    current_file.language = language_from_filename(filename)
            continue

        match = HUNK_RE.match(raw_line)
        if match:
            if current_file is None:
                current_file = DiffFile(filename="unknown", language="unknown")
                files.append(current_file)
            old_start = int(match.group("old_start"))
            old_lines = int(match.group("old_lines") or "1")
            new_start = int(match.group("new_start"))
            new_lines = int(match.group("new_lines") or "1")
            current_hunk = DiffHunk(
                old_start=old_start,
                old_lines=old_lines,
                new_start=new_start,
                new_lines=new_lines,
            )
            current_file.hunks.append(current_hunk)
            old_line = old_start
            new_line = new_start
            continue

        if current_file is None or current_hunk is None:
            continue

        if raw_line.startswith("\\ No newline"):
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            content = raw_line[1:]
            current_hunk.changed_lines.append(ChangedLine(new_line, "added", content))
            current_file.additions += 1
            new_line += 1
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            content = raw_line[1:]
            current_hunk.changed_lines.append(ChangedLine(old_line, "deleted", content))
            current_file.deletions += 1
            old_line += 1
        else:
            content = raw_line[1:] if raw_line.startswith(" ") else raw_line
            current_hunk.changed_lines.append(ChangedLine(new_line, "context", content))
            old_line += 1
            new_line += 1

    return files


def diff_files_to_text(files: List[DiffFile]) -> str:
    chunks = []
    for diff_file in files:
        chunks.append("File: %s (%s)" % (diff_file.filename, diff_file.language))
        for hunk in diff_file.hunks:
            chunks.append("@@ -%s,%s +%s,%s @@" % (hunk.old_start, hunk.old_lines, hunk.new_start, hunk.new_lines))
            for line in hunk.changed_lines:
                prefix = {"added": "+", "deleted": "-", "context": " "}.get(line.change_type, " ")
                chunks.append("%s%s" % (prefix, line.content))
    return "\n".join(chunks)
