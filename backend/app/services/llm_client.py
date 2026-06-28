import json
import os
from typing import Iterable, List, Optional

from app.schemas.diff import DiffFile
from app.schemas.review import ReviewIssueDraft
from app.services.rule_retriever import RuleChunk


class LLMClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = (base_url or os.getenv("LLM_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.model = model or os.getenv("LLM_MODEL") or "gpt-4o-mini"

    @property
    def mock_mode(self) -> bool:
        return not bool(self.api_key)

    def review_diff(self, diff_files: List[DiffFile], rules: List[RuleChunk]) -> List[ReviewIssueDraft]:
        if self.mock_mode:
            return self._mock_review(diff_files, rules)
        return self._remote_review(diff_files, rules)

    def stream_chat(self, messages: List[dict]) -> Iterable[str]:
        if self.mock_mode:
            yield "mock streaming response"
            return
        yield self.chat(messages)

    def chat(self, messages: List[dict]) -> str:
        if self.mock_mode:
            return "Mock LLM response: no LLM_API_KEY configured."
        return self._post_chat_completion(messages)

    def _remote_review(self, diff_files: List[DiffFile], rules: List[RuleChunk]) -> List[ReviewIssueDraft]:
        prompt = _build_review_prompt(diff_files, rules)
        content = self._post_chat_completion(
            [
                {"role": "system", "content": "You are a precise code review agent. Return JSON array only."},
                {"role": "user", "content": prompt},
            ]
        )
        try:
            raw_issues = json.loads(_strip_code_fence(content))
        except json.JSONDecodeError:
            return [
                ReviewIssueDraft(
                    filename=diff_files[0].filename if diff_files else "unknown",
                    line_number=None,
                    severity="Low",
                    issue_type="LLM Response",
                    description="LLM returned a non-JSON response, so the raw response was preserved in the suggestion.",
                    suggestion=content[:1000],
                    confidence="low",
                )
            ]
        return [_issue_from_dict(item) for item in raw_issues if isinstance(item, dict)]

    def _post_chat_completion(self, messages: List[dict]) -> str:
        import httpx

        headers = {"Authorization": "Bearer %s" % self.api_key, "Content-Type": "application/json"}
        payload = {"model": self.model, "messages": messages, "temperature": 0.2}
        response = httpx.post("%s/chat/completions" % self.base_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]

    def _mock_review(self, diff_files: List[DiffFile], rules: List[RuleChunk]) -> List[ReviewIssueDraft]:
        issues: List[ReviewIssueDraft] = []
        rule_reference = ", ".join(sorted({rule.source for rule in rules})) or "built-in rules"
        for diff_file in diff_files:
            for hunk in diff_file.hunks:
                for line in hunk.changed_lines:
                    if line.change_type != "added":
                        continue
                    lowered = line.content.lower()
                    if "eval(" in lowered or "exec(" in lowered:
                        issues.append(
                            ReviewIssueDraft(
                                filename=diff_file.filename,
                                line_number=line.line_number,
                                severity="High",
                                issue_type="Security",
                                description="新增代码直接执行动态输入，存在远程代码执行或权限绕过风险。",
                                suggestion="避免使用 eval/exec 处理外部输入，改为白名单解析、显式映射或安全表达式解析器。",
                                confidence="high",
                                related_code=line.content,
                                rule_reference=rule_reference,
                            )
                        )
                    elif any(secret in lowered for secret in ["password", "secret", "token", "api_key"]):
                        issues.append(
                            ReviewIssueDraft(
                                filename=diff_file.filename,
                                line_number=line.line_number,
                                severity="Medium",
                                issue_type="Secret Management",
                                description="新增代码疑似包含敏感信息或硬编码凭据，可能导致密钥泄露。",
                                suggestion="将敏感配置移到环境变量、密钥管理服务或受保护的配置文件中，并避免写入日志。",
                                confidence="medium",
                                related_code=line.content,
                                rule_reference=rule_reference,
                            )
                        )
                    elif "select *" in lowered or ("where" in lowered and "{" in lowered):
                        issues.append(
                            ReviewIssueDraft(
                                filename=diff_file.filename,
                                line_number=line.line_number,
                                severity="High",
                                issue_type="SQL Security",
                                description="SQL 语句可能存在过宽查询或字符串拼接注入风险。",
                                suggestion="只查询必要字段，并使用参数化查询或 ORM 参数绑定。",
                                confidence="medium",
                                related_code=line.content,
                                rule_reference=rule_reference,
                            )
                        )
                    elif "except" in lowered and "pass" in lowered:
                        issues.append(
                            ReviewIssueDraft(
                                filename=diff_file.filename,
                                line_number=line.line_number,
                                severity="Medium",
                                issue_type="Exception Handling",
                                description="异常被直接吞掉，可能隐藏真实失败并影响问题定位。",
                                suggestion="记录必要上下文，处理可恢复异常，无法恢复时重新抛出或返回明确错误。",
                                confidence="medium",
                                related_code=line.content,
                                rule_reference=rule_reference,
                            )
                        )
                    elif "print(" in lowered:
                        issues.append(
                            ReviewIssueDraft(
                                filename=diff_file.filename,
                                line_number=line.line_number,
                                severity="Low",
                                issue_type="Logging",
                                description="生产代码中新增 print 调试输出，不利于日志分级和检索。",
                                suggestion="改用项目统一 logger，并设置合适的日志级别与结构化字段。",
                                confidence="medium",
                                related_code=line.content,
                                rule_reference=rule_reference,
                            )
                        )
        if not issues and diff_files:
            first = _first_added_line(diff_files[0])
            issues.append(
                ReviewIssueDraft(
                    filename=diff_files[0].filename,
                    line_number=first.line_number if first else None,
                    severity="Low",
                    issue_type="Maintainability",
                    description="mock 模式未发现明确高风险问题，请重点确认新增逻辑是否覆盖边界条件和异常路径。",
                    suggestion="为新增代码补充单元测试，覆盖成功、失败、空输入和权限边界场景。",
                    confidence="low",
                    related_code=first.content if first else "",
                    rule_reference=rule_reference,
                )
            )
        return issues


def _first_added_line(diff_file: DiffFile):
    for hunk in diff_file.hunks:
        for line in hunk.changed_lines:
            if line.change_type == "added":
                return line
    return None


def _build_review_prompt(diff_files: List[DiffFile], rules: List[RuleChunk]) -> str:
    rules_text = "\n\n".join("[%s]\n%s" % (rule.source, rule.content) for rule in rules)
    files_text = []
    for diff_file in diff_files:
        files_text.append("File: %s (%s)" % (diff_file.filename, diff_file.language))
        for hunk in diff_file.hunks:
            for line in hunk.changed_lines:
                if line.change_type == "added":
                    files_text.append("+%s: %s" % (line.line_number, line.content))
                elif line.change_type == "deleted":
                    files_text.append("-%s: %s" % (line.line_number, line.content))
    return (
        "Review these changes and return a JSON array. Each item must contain filename, line_number, "
        "severity, issue_type, description, suggestion, confidence, related_code, and rule_reference.\n\n"
        "Rules:\n%s\n\nDiff:\n%s" % (rules_text, "\n".join(files_text))
    )


def _strip_code_fence(content: str) -> str:
    content = content.strip()
    if content.startswith("```"):
        lines = content.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return content


def _issue_from_dict(item: dict) -> ReviewIssueDraft:
    return ReviewIssueDraft(
        filename=str(item.get("filename") or "unknown"),
        line_number=item.get("line_number"),
        severity=str(item.get("severity") or "Low"),
        issue_type=str(item.get("issue_type") or "General"),
        description=str(item.get("description") or ""),
        suggestion=str(item.get("suggestion") or ""),
        confidence=str(item.get("confidence") or "low"),
        related_code=str(item.get("related_code") or ""),
        rule_reference=str(item.get("rule_reference") or ""),
    )
