from app.database import SessionLocal, init_db
from app.models.review import ReviewLog
from app.services.review_orchestrator import ReviewOrchestrator


SAMPLE_DIFF = "\n".join(
    [
        "diff --git a/app/main.py b/app/main.py",
        "--- a/app/main.py",
        "+++ b/app/main.py",
        "@@ -1,2 +1,4 @@",
        " import os",
        "+password = secret",
        "+eval(user_input)",
        " print(hello)",
        "",
    ]
)


def test_uploaded_diff_task_records_all_sse_steps_in_order(monkeypatch):
    monkeypatch.setenv("LLM_MOCK_MODE", "true")
    init_db()
    db = SessionLocal()
    try:
        orchestrator = ReviewOrchestrator(db)
        task = orchestrator.create_uploaded_diff_task(source_url="sample.diff")

        orchestrator.run_uploaded_diff_for_task(task.id, SAMPLE_DIFF)

        logs = db.query(ReviewLog).filter(ReviewLog.task_id == task.id).order_by(ReviewLog.id.asc()).all()
        assert [log.step for log in logs] == [
            "planning",
            "fetching_diff",
            "parsing_diff",
            "retrieving_rules",
            "reviewing_code",
            "self_checking",
            "generating_report",
            "final",
        ]
    finally:
        db.close()
