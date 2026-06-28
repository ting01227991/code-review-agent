import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def new_id() -> str:
    return str(uuid.uuid4())


class ReviewTask(Base):
    __tablename__ = "review_tasks"

    id = Column(String(36), primary_key=True, default=new_id)
    source_type = Column(String(32), nullable=False)
    source_url = Column(Text, nullable=True)
    status = Column(String(32), nullable=False, default="pending")
    report_markdown = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)

    issues = relationship("ReviewIssue", back_populates="task", cascade="all, delete-orphan")
    logs = relationship("ReviewLog", back_populates="task", cascade="all, delete-orphan", order_by="ReviewLog.created_at")


class ReviewIssue(Base):
    __tablename__ = "review_issues"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(36), ForeignKey("review_tasks.id"), nullable=False)
    filename = Column(Text, nullable=False)
    line_number = Column(Integer, nullable=True)
    severity = Column(String(16), nullable=False)
    issue_type = Column(String(64), nullable=False)
    description = Column(Text, nullable=False)
    suggestion = Column(Text, nullable=False)
    confidence = Column(String(16), nullable=False)
    related_code = Column(Text, nullable=True)
    rule_reference = Column(Text, nullable=True)

    task = relationship("ReviewTask", back_populates="issues")


class ReviewLog(Base):
    __tablename__ = "review_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(36), ForeignKey("review_tasks.id"), nullable=False)
    step = Column(String(64), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    task = relationship("ReviewTask", back_populates="logs")
