from sqlalchemy.orm import Session

from app.models.review import ReviewLog


class TaskLogger:
    def __init__(self, db: Session, task_id: str):
        self.db = db
        self.task_id = task_id

    def log(self, step: str, message: str) -> None:
        self.db.add(ReviewLog(task_id=self.task_id, step=step, message=message))
        self.db.commit()
