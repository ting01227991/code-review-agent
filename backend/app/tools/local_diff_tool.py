from typing import List

from app.schemas.diff import DiffFile
from app.services.diff_parser import parse_unified_diff


def parse_local_diff(diff_text: str) -> List[DiffFile]:
    return parse_unified_diff(diff_text)
