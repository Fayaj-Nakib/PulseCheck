from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from .database import SessionLocal
from . import models

scheduler = BackgroundScheduler()


def run_task_job(task_id: int):
    """Called automatically by the scheduler on each trigger."""
    db = SessionLocal()
    try:
        task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if not task or not task.is_active:
            return

        from .routers.tasks import execute_task
        status, message = execute_task(task)

        log = models.TaskLog(task_id=task.id, status=status, message=message)
        db.add(log)
        db.commit()
        print(f"[Scheduler] Task '{task.name}' → {status}: {message}")

        # Send email alert if task failed and alert_email is set
        if status == "failed" and task.alert_email:
            from .email_service import send_failure_alert
            send_failure_alert(task.name, message, task.alert_email)

    except Exception as e:
        print(f"[Scheduler] Error running task {task_id}: {e}")
    finally:
        db.close()



def build_trigger(task: models.Task):
    """Build the correct APScheduler trigger based on schedule_type."""
    if task.schedule_type == "cron" and task.cron_expression:
        # Parse "MIN HOUR DOM MON DOW" → APScheduler CronTrigger fields
        parts = task.cron_expression.strip().split()
        if len(parts) != 5:
            raise ValueError(f"Invalid cron expression: '{task.cron_expression}'. Expected 5 fields.")
        minute, hour, day, month, day_of_week = parts
        return CronTrigger(
            minute=minute,
            hour=hour,
            day=day,
            month=month,
            day_of_week=day_of_week,
        )
    else:
        seconds = task.interval_seconds or 3600
        return IntervalTrigger(seconds=seconds)


def schedule_task(task: models.Task):
    """Add or replace a scheduler job for this task."""
    job_id = f"task_{task.id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    if not task.is_active:
        return

    try:
        trigger = build_trigger(task)
        scheduler.add_job(
            run_task_job,
            trigger=trigger,
            id=job_id,
            args=[task.id],
            replace_existing=True,
        )
        schedule_desc = task.cron_expression if task.schedule_type == "cron" else f"every {task.interval_seconds}s"
        print(f"[Scheduler] Scheduled '{task.name}' ({schedule_desc})")
    except ValueError as e:
        print(f"[Scheduler] Could not schedule task {task.id}: {e}")


def unschedule_task(task_id: int):
    """Remove the scheduler job for this task."""
    job_id = f"task_{task_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
        print(f"[Scheduler] Removed task_{task_id}")


def start_scheduler():
    """Load all active tasks from DB and start the scheduler."""
    db = SessionLocal()
    try:
        tasks = db.query(models.Task).filter(models.Task.is_active == True).all()
        for task in tasks:
            schedule_task(task)
    finally:
        db.close()

    if not scheduler.running:
        scheduler.start()
        print(f"[Scheduler] Started with {len(scheduler.get_jobs())} job(s)")
