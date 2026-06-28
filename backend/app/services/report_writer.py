from typing import List, Optional

from app.schemas.diff import DiffFile
from app.schemas.review import ReviewIssueDraft


def build_markdown_report(
    source: str,
    source_url: Optional[str],
    diff_files: List[DiffFile],
    issues: List[ReviewIssueDraft],
) -> str:
    additions = sum(diff_file.additions for diff_file in diff_files)
    deletions = sum(diff_file.deletions for diff_file in diff_files)
    overall_risk = _overall_risk(issues)
    can_merge = "否，建议修复 High 风险问题后再合并" if overall_risk == "High" else "是，但建议按风险优先级处理审查意见"

    lines = [
        "# Code Review Report",
        "",
        "## 1. 审查对象",
        "",
        "* 来源：%s" % source,
        "* 分支/PR/MR：%s" % (source_url or "本地 diff 文件"),
        "* 变更文件数量：%s" % len(diff_files),
        "* 新增行数：%s" % additions,
        "* 删除行数：%s" % deletions,
        "",
        "## 2. 总体结论",
        "",
        "* 是否建议合并：%s" % can_merge,
        "* 总体风险等级：%s" % overall_risk,
        "* 主要问题概述：共发现 %s 条审查意见，其中 High %s 条、Medium %s 条、Low %s 条。"
        % (
            len(issues),
            _count(issues, "High"),
            _count(issues, "Medium"),
            _count(issues, "Low"),
        ),
        "",
        "## 3. 关键问题列表",
        "",
    ]

    if not issues:
        lines.extend(["未发现明确问题。", ""])
    for index, issue in enumerate(issues, start=1):
        lines.extend(
            [
                "### 问题 %s" % index,
                "",
                "* 文件：%s" % issue.filename,
                "* 行号：%s" % (issue.line_number if issue.line_number is not None else "未知"),
                "* 风险等级：%s" % issue.severity,
                "* 问题类型：%s" % issue.issue_type,
                "* 问题描述：%s" % issue.description,
                "* 相关代码：`%s`" % issue.related_code.replace("`", "\\`"),
                "* 修改建议：%s" % issue.suggestion,
                "* 参考规范：%s" % (issue.rule_reference or "内置代码规范知识库"),
                "* 置信度：%s" % issue.confidence,
                "",
            ]
        )

    lines.extend(
        [
            "## 4. 代码质量建议",
            "",
            "优先为新增逻辑补充单元测试，保持函数职责清晰，避免将错误处理、数据访问和业务逻辑混在同一层。",
            "",
            "## 5. 安全与性能风险",
            "",
            _security_performance_summary(issues),
            "",
            "## 6. 最终建议",
            "",
            "按 High、Medium、Low 的顺序处理问题；如果当前为 mock 模式，请在配置真实 LLM 后重新审查一次以获得更完整的语义分析。",
            "",
        ]
    )
    return "\n".join(lines)


def _count(issues: List[ReviewIssueDraft], severity: str) -> int:
    return sum(1 for issue in issues if issue.severity == severity)


def _overall_risk(issues: List[ReviewIssueDraft]) -> str:
    severities = {issue.severity for issue in issues}
    if "High" in severities:
        return "High"
    if "Medium" in severities:
        return "Medium"
    return "Low"


def _security_performance_summary(issues: List[ReviewIssueDraft]) -> str:
    relevant = [issue for issue in issues if issue.issue_type in {"Security", "SQL Security", "Performance", "Secret Management"}]
    if not relevant:
        return "未发现明确的安全或性能高风险问题，但仍建议结合业务场景复核权限、输入校验和慢查询风险。"
    return "发现 %s 条安全或性能相关风险，请优先复核输入校验、密钥管理、SQL 查询和资源消耗路径。" % len(relevant)
