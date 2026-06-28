import json
import time
from typing import Generator, List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.models.review import ReviewLog, ReviewTask
from app.services.review_orchestrator import ReviewOrchestrator


router = APIRouter(prefix="/api/review", tags=["review"])


class UrlReviewRequest(BaseModel):
    url: str


class TaskSummary(BaseModel):
    id: str
    source_type: str
    source_url: Optional[str]
    status: str
    created_at: str
    finished_at: Optional[str]


@router.post("/from-url")
def review_from_url(
    payload: UrlReviewRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    try:
        task = ReviewOrchestrator(db).create_url_task(payload.url)
        background_tasks.add_task(_run_url_review_background, task.id, payload.url)
        return _accepted_response(task.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to create URL review task: %s" % exc)


@router.post("/upload-diff")
async def upload_diff(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    filename = file.filename or "uploaded.diff"
    if not filename.endswith((".diff", ".patch", ".txt")):
        raise HTTPException(status_code=400, detail="Please upload a .diff, .patch, or .txt file.")
    raw = await file.read()
    try:
        diff_text = raw.decode("utf-8")
    except UnicodeDecodeError:
        diff_text = raw.decode("utf-8", errors="replace")
    try:
        task = ReviewOrchestrator(db).create_uploaded_diff_task(source_url=filename)
        background_tasks.add_task(_run_uploaded_diff_background, task.id, diff_text)
        return _accepted_response(task.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to create diff review task: %s" % exc)


@router.get("/stream/{task_id}")
def stream_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(ReviewTask).filter(ReviewTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return StreamingResponse(_event_stream(db, task_id), media_type="text/event-stream")


@router.get("/tasks")
def list_tasks(db: Session = Depends(get_db)) -> List[dict]:
    tasks = db.query(ReviewTask).order_by(ReviewTask.created_at.desc()).limit(50).all()
    return [_task_summary(task) for task in tasks]


@router.get("/tasks/{task_id}")
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(ReviewTask).filter(ReviewTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return {
        **_task_summary(task),
        "report": task.report_markdown,
        "issues": [
            {
                "id": issue.id,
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
            for issue in task.issues
        ],
        "logs": [
            {
                "id": log.id,
                "step": log.step,
                "message": log.message,
                "created_at": log.created_at.isoformat(),
            }
            for log in task.logs
        ],
    }


def _event_stream(db: Session, task_id: str) -> Generator[str, None, None]:
    seen = set()
    while True:
        logs = db.query(ReviewLog).filter(ReviewLog.task_id == task_id).order_by(ReviewLog.created_at.asc()).all()
        for log in logs:
            if log.id in seen:
                continue
            seen.add(log.id)
            payload = {"step": log.step, "message": log.message, "created_at": log.created_at.isoformat()}
            yield "event: %s\ndata: %s\n\n" % (log.step, json.dumps(payload, ensure_ascii=False))
        task = db.query(ReviewTask).filter(ReviewTask.id == task_id).first()
        if task and task.status in {"completed", "failed"} and logs and logs[-1].step == "final":
            break
        time.sleep(0.5)


def _accepted_response(task_id: str) -> dict:
    return {
        "task_id": task_id,
        "status": "queued",
        "stream_url": "/api/review/stream/%s" % task_id,
        "detail_url": "/api/review/tasks/%s" % task_id,
        "message": "Review task accepted. Connect to stream_url to watch Agent progress.",
    }


def _run_uploaded_diff_background(task_id: str, diff_text: str) -> None:
    db = SessionLocal()
    try:
        ReviewOrchestrator(db).run_uploaded_diff_for_task(task_id, diff_text)
    finally:
        db.close()


def _run_url_review_background(task_id: str, url: str) -> None:
    db = SessionLocal()
    try:
        ReviewOrchestrator(db).run_url_review_for_task(task_id, url)
    finally:
        db.close()


def _task_summary(task: ReviewTask) -> dict:
    return {
        "id": task.id,
        "source_type": task.source_type,
        "source_url": task.source_url,
        "status": task.status,
        "created_at": task.created_at.isoformat(),
        "finished_at": task.finished_at.isoformat() if task.finished_at else None,
    }
