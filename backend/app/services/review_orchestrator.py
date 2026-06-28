from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.agents.code_review_agent import CodeReviewAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.reviewer_agent import ReviewerAgent
from app.agents.tool_executor import ToolExecutor
from app.agents.writer_agent import WriterAgent
from app.config import get_settings
from app.models.review import ReviewIssue, ReviewTask
from app.schemas.diff import DiffFile, diff_file_to_dict
from app.schemas.review import ReviewIssueDraft
from app.services.diff_parser import diff_files_to_text, parse_unified_diff
from app.services.llm_client import LLMClient
from app.services.rule_retriever import RuleChunk, RuleRetriever
from app.services.task_logger import TaskLogger


class ReviewOrchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.planner = PlannerAgent()
        self.tool_executor = ToolExecutor()
        self.reviewer = ReviewerAgent()
        self.writer = WriterAgent()

    def create_task(self, source_type: str, source_url: Optional[str]) -> ReviewTask:
        task = ReviewTask(source_type=source_type, source_url=source_url, status="pending")
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def create_uploaded_diff_task(self, source_url: Optional[str] = None) -> ReviewTask:
        plan = self.planner.plan_local_diff()
        return self.create_task(plan.source_type, source_url)

    def create_url_task(self, url: str) -> ReviewTask:
        plan = self.planner.plan_from_url(url)
        return self.create_task(plan.source_type, url)

    def run_uploaded_diff(self, diff_text: str, source_url: Optional[str] = None) -> dict:
        task = self.create_uploaded_diff_task(source_url)
        return self.run_uploaded_diff_for_task(task.id, diff_text)

    def run_uploaded_diff_for_task(self, task_id: str, diff_text: str) -> dict:
        task = self._get_task(task_id)
        return self._run_review(
            task,
            diff_text,
            planning_message="Planner Agent 已制定本地 diff 审查计划。",
            fetching_message="已读取上传的 diff 内容。",
        )

    def run_url_review(self, url: str) -> dict:
        plan = self.planner.plan_from_url(url)
        task = self.create_task(plan.source_type, url)
        return self.run_url_review_for_task(task.id, url)

    def run_url_review_for_task(self, task_id: str, url: str) -> dict:
        task = self._get_task(task_id)
        plan = self.planner.plan_from_url(url)
        logger = TaskLogger(self.db, task.id)
        try:
            task.status = "running"
            self.db.commit()
            logger.log("planning", "Planner Agent 已识别输入类型：%s" % plan.source_type)
            logger.log("fetching_diff", "正在调用 %s 拉取 diff。" % plan.tool_name)
            diff_text = self.tool_executor.fetch_url_diff(plan.source_type, url)
            return self._run_review(task, diff_text)
        except Exception as exc:
            task.status = "failed"
            task.finished_at = datetime.utcnow()
            logger.log("final", "任务失败：%s" % exc)
            self.db.commit()
            raise

    def _get_task(self, task_id: str) -> ReviewTask:
        task = self.db.query(ReviewTask).filter(ReviewTask.id == task_id).first()
        if task is None:
            raise ValueError("Review task not found: %s" % task_id)
        return task

    def _run_review(
        self,
        task: ReviewTask,
        diff_text: str,
        planning_message: Optional[str] = None,
        fetching_message: Optional[str] = None,
    ) -> dict:
        logger = TaskLogger(self.db, task.id)
        try:
            task.status = "running"
            self.db.commit()
            if planning_message:
                logger.log("planning", planning_message)
            if fetching_message:
                logger.log("fetching_diff", fetching_message)

            logger.log("parsing_diff", "Diff Parser 正在解析变更文件、行号和代码块。")
            diff_files = parse_unified_diff(diff_text)
            if not diff_files:
                raise ValueError("No files were found in the uploaded diff.")

            logger.log("retrieving_rules", "Rule Retriever 正在检索相关代码规范。")
            rules = self._retrieve_rules(diff_files)

            logger.log("reviewing_code", "Code Review Agent 正在生成审查意见。")
            llm_client = LLMClient(
                api_key=self.settings.llm_api_key,
                base_url=self.settings.llm_base_url,
                model=self.settings.llm_model,
                provider=self.settings.llm_provider,
                chat_path=self.settings.llm_chat_path,
                auth_header=self.settings.llm_auth_header,
                auth_scheme=self.settings.llm_auth_scheme,
                extra_headers=self.settings.llm_extra_headers,
                mock_mode=self.settings.llm_mock_mode,
                require_api_key=self.settings.llm_require_api_key,
                timeout_seconds=self.settings.llm_timeout_seconds,
                temperature=self.settings.llm_temperature,
            )
            review_agent = CodeReviewAgent(llm_client)
            issues = review_agent.review(diff_files, rules)

            logger.log("self_checking", "Reviewer Agent 正在二次复核并过滤空泛意见。")
            checked_issues = self.reviewer.self_check(issues)

            logger.log("generating_report", "Writer Agent 正在生成 Markdown 审查报告。")
            report = self.writer.write(task.source_type, task.source_url, diff_files, checked_issues)
            self._persist_result(task, checked_issues, report)
            logger.log("final", "审查完成，已生成结构化报告。")

            return {
                "task_id": task.id,
                "status": task.status,
                "report": report,
                "issues": [_issue_to_response(issue) for issue in checked_issues],
                "diff_files": [diff_file_to_dict(diff_file) for diff_file in diff_files],
            }
        except Exception as exc:
            task.status = "failed"
            task.finished_at = datetime.utcnow()
            self.db.commit()
            logger.log("final", "任务失败：%s" % exc)
            raise

    def _retrieve_rules(self, diff_files: List[DiffFile]) -> List[RuleChunk]:
        retriever = RuleRetriever.from_directory(self.settings.knowledge_base_dir)
        rules_by_key = {}
        for diff_file in diff_files:
            diff_text = diff_files_to_text([diff_file])
            for rule in retriever.retrieve(diff_file.language, diff_text, top_k=3):
                rules_by_key[(rule.source, rule.title)] = rule
        return list(rules_by_key.values())

    def _persist_result(self, task: ReviewTask, issues: List[ReviewIssueDraft], report: str) -> None:
        for issue in issues:
            self.db.add(
                ReviewIssue(
                    task_id=task.id,
                    filename=issue.filename,
                    line_number=issue.line_number,
                    severity=issue.severity,
                    issue_type=issue.issue_type,
                    description=issue.description,
                    suggestion=issue.suggestion,
                    confidence=issue.confidence,
                    related_code=issue.related_code,
                    rule_reference=issue.rule_reference,
                )
            )
        task.report_markdown = report
        task.status = "completed"
        task.finished_at = datetime.utcnow()
        self.db.commit()


def _issue_to_response(issue: ReviewIssueDraft) -> dict:
    return {
        "filename": issue.filename,
        "line_number": issue.line_number,
        "severity": issue.severity,
        "issue_type": issue.issue_type,
        "description": issue.description,
        "suggestion": issue.suggestion,
        "confidence": issue.confidence,
        "related_code": issue.related_code,
        "rule_reference": issue.rule_reference,
    }
