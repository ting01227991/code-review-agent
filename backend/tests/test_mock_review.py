from app.schemas.diff import ChangedLine, DiffFile, DiffHunk
from app.services.llm_client import LLMClient
from app.services.report_writer import build_markdown_report
from app.services.rule_retriever import RuleChunk


def test_mock_review_generates_specific_issues_with_file_line_and_severity():
    diff_file = DiffFile(
        filename="app/main.py",
        language="python",
        additions=2,
        deletions=0,
        hunks=[
            DiffHunk(
                old_start=1,
                old_lines=0,
                new_start=1,
                new_lines=2,
                changed_lines=[
                    ChangedLine(line_number=1, change_type="added", content='password = "secret"'),
                    ChangedLine(line_number=2, change_type="added", content="eval(user_input)"),
                ],
            )
        ],
    )
    rules = [RuleChunk(source="python.md", title="Python security", content="Avoid eval and hard-coded secrets.")]

    issues = LLMClient(api_key=None, mock_mode="true").review_diff([diff_file], rules)

    assert issues[0].filename == "app/main.py"
    assert issues[0].line_number == 1
    assert issues[0].severity in {"High", "Medium", "Low"}
    assert issues[0].description
    assert issues[0].suggestion
    assert issues[0].confidence in {"high", "medium", "low"}


def test_report_writer_includes_summary_and_issue_details():
    diff_file = DiffFile(filename="app/main.py", language="python", additions=1, deletions=0, hunks=[])
    issues = LLMClient(api_key=None, mock_mode="true").review_diff(
        [diff_file],
        [RuleChunk(source="python.md", title="Python", content="Avoid eval.")],
    )

    report = build_markdown_report(
        source="local_diff",
        source_url=None,
        diff_files=[diff_file],
        issues=issues,
    )

    assert "# Code Review Report" in report
    assert "app/main.py" in report
    assert "是否建议合并" in report
