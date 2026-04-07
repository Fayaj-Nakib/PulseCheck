from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/stats", tags=["Stats"])


@router.get("/", response_model=schemas.StatsResponse)
def get_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    tasks = db.query(models.Task).filter(models.Task.user_id == current_user.id).all()
    task_ids = [t.id for t in tasks]

    all_logs = db.query(models.TaskLog).filter(
        models.TaskLog.task_id.in_(task_ids)
    ).all()

    recent_logs = sorted(all_logs, key=lambda l: l.executed_at, reverse=True)[:10]

    return {
        "total_tasks": len(tasks),
        "active_tasks": sum(1 for t in tasks if t.is_active),
        "total_executions": len(all_logs),
        "successful_executions": sum(1 for l in all_logs if l.status == "success"),
        "failed_executions": sum(1 for l in all_logs if l.status == "failed"),
        "recent_logs": recent_logs,
    }
