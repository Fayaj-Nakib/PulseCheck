from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import httpx
from .. import models, schemas, auth
from ..database import get_db
from ..scheduler import schedule_task, unschedule_task

router = APIRouter(prefix="/tasks", tags=["Tasks"])

VALID_TASK_TYPES = ["http_ping", "weather_fetch", "cleanup"]


def execute_task(task: models.Task) -> tuple:
    """Run the task and return (status, message)."""
    try:
        if task.task_type == "http_ping":
            if not task.target:
                return "failed", "No target URL provided for http_ping"
            with httpx.Client(timeout=10) as client:
                r = client.get(task.target)
                return "success", (
                    f"Pinged {task.target} — "
                    f"Status: {r.status_code}, "
                    f"Response time: {r.elapsed.total_seconds():.2f}s"
                )

        elif task.task_type == "weather_fetch":
            with httpx.Client(timeout=10) as client:
                r = client.get(
                    "https://api.open-meteo.com/v1/forecast"
                    "?latitude=23.8103&longitude=90.4125&current_weather=true"
                )
                weather = r.json()["current_weather"]
                return "success", (
                    f"Dhaka weather — "
                    f"Temp: {weather['temperature']}°C, "
                    f"Wind: {weather['windspeed']} km/h"
                )

        elif task.task_type == "cleanup":
            return "success", f"Cleanup completed at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC"

        else:
            return "failed", f"Unknown task type: {task.task_type}"

    except Exception as e:
        return "failed", str(e)


@router.post("/", response_model=schemas.TaskResponse)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if task.task_type not in VALID_TASK_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"task_type must be one of: {VALID_TASK_TYPES}"
        )
    new_task = models.Task(**task.model_dump(), user_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    schedule_task(new_task)   # register with scheduler
    return new_task


@router.get("/", response_model=List[schemas.TaskResponse])
def list_tasks(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.Task).filter(models.Task.user_id == current_user.id).all()


@router.get("/{task_id}", response_model=schemas.TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=schemas.TaskResponse)
def update_task(
    task_id: int,
    update: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    schedule_task(task)   # update scheduler with new interval / active state
    return task


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    unschedule_task(task.id)  # remove from scheduler before deleting
    db.delete(task)
    db.commit()
    return {"message": f"Task '{task.name}' deleted successfully"}


@router.post("/{task_id}/run", response_model=schemas.TaskLogResponse)
def run_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    status, message = execute_task(task)

    log = models.TaskLog(task_id=task.id, status=status, message=message)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
