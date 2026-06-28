from typing import List

from app.schemas.diff import DiffFile
from app.schemas.review import ReviewIssueDraft
from app.services.llm_client import LLMClient
from app.services.rule_retriever import RuleChunk


class CodeReviewAgent:
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def review(self, diff_files: List[DiffFile], rules: List[RuleChunk]) -> List[ReviewIssueDraft]:
        return self.llm_client.review_diff(diff_files, rules)
