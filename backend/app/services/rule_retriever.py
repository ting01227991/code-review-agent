import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional


TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|[\u4e00-\u9fff]+")


@dataclass
class RuleChunk:
    source: str
    title: str
    content: str
    score: float = 0.0


def _tokens(text: str) -> List[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def _term_frequency(tokens: Iterable[str]) -> Dict[str, float]:
    counts: Dict[str, float] = {}
    total = 0
    for token in tokens:
        counts[token] = counts.get(token, 0.0) + 1.0
        total += 1
    if total == 0:
        return counts
    return {token: count / total for token, count in counts.items()}


def _cosine(left: Dict[str, float], right: Dict[str, float]) -> float:
    numerator = sum(value * right.get(token, 0.0) for token, value in left.items())
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


class RuleRetriever:
    def __init__(self, chunks: List[RuleChunk]):
        self.chunks = chunks
        self._vectors = [_term_frequency(_tokens(chunk.title + "\n" + chunk.content)) for chunk in chunks]

    @classmethod
    def from_documents(cls, documents: Dict[str, str]) -> "RuleRetriever":
        chunks = []
        for source, content in documents.items():
            title = _first_title(content) or Path(source).stem.replace("_", " ").title()
            for index, chunk_text in enumerate(_split_document(content)):
                chunks.append(RuleChunk(source=source, title="%s #%s" % (title, index + 1), content=chunk_text))
        return cls(chunks)

    @classmethod
    def from_directory(cls, directory: Path) -> "RuleRetriever":
        documents = {}
        if directory.exists():
            for path in sorted(directory.glob("*.md")):
                documents[path.name] = path.read_text(encoding="utf-8")
        return cls.from_documents(documents)

    def retrieve(self, language: str, diff_text: str, top_k: int = 5) -> List[RuleChunk]:
        query = "%s %s %s" % (language, diff_text, _query_expansion(diff_text))
        query_vector = _term_frequency(_tokens(query))
        scored = []
        for chunk, vector in zip(self.chunks, self._vectors):
            language_boost = 0.15 if language.lower() in (chunk.source.lower() + " " + chunk.title.lower() + " " + chunk.content.lower()) else 0.0
            score = _cosine(query_vector, vector) + language_boost
            scored.append(RuleChunk(source=chunk.source, title=chunk.title, content=chunk.content, score=score))
        scored.sort(key=lambda item: item.score, reverse=True)
        return [chunk for chunk in scored[:top_k] if chunk.score > 0]


def _first_title(content: str) -> Optional[str]:
    for line in content.splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return None


def _split_document(content: str, max_chars: int = 900) -> List[str]:
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", content) if paragraph.strip()]
    chunks: List[str] = []
    current = ""
    for paragraph in paragraphs:
        if current and len(current) + len(paragraph) + 2 > max_chars:
            chunks.append(current)
            current = paragraph
        else:
            current = paragraph if not current else current + "\n\n" + paragraph
    if current:
        chunks.append(current)
    return chunks or [content]


def _query_expansion(text: str) -> str:
    lowered = text.lower()
    expansions = []
    if "logger" in lowered or "log." in lowered:
        expansions.extend(["logging", "logs", "structured logs"])
    if any(word in lowered for word in ["password", "secret", "token", "api_key"]):
        expansions.extend(["sensitive", "secret", "credential"])
    if "eval(" in lowered or "exec(" in lowered:
        expansions.extend(["security", "avoid eval exec"])
    if "select *" in lowered or " where " in lowered:
        expansions.extend(["sql security injection parameterized query"])
    return " ".join(expansions)
