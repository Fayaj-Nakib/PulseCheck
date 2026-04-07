from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


# --- Auth ---

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str


# --- Tasks ---

class TaskCreate(BaseModel):
    name: str
    description: Optional[str] = None
    task_type: str                          # http_ping | weather_fetch | cleanup
    target: Optional[str] = None
    schedule_type: str = "interval"         # interval | cron
    interval_seconds: Optional[int] = 3600
    cron_expression: Optional[str] = None  # e.g. "0 9 * * 1-5"
    alert_email: Optional[str] = None      # email to notify on failure


class TaskUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    interval_seconds: Optional[int] = None
    cron_expression: Optional[str] = None
    alert_email: Optional[str] = None


class TaskLogResponse(BaseModel):
    id: int
    status: str
    message: str
    executed_at: datetime

    model_config = {"from_attributes": True}


class TaskResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    task_type: str
    target: Optional[str]
    schedule_type: str
    interval_seconds: Optional[int]
    cron_expression: Optional[str]
    alert_email: Optional[str]
    is_active: bool
    created_at: datetime
    logs: List[TaskLogResponse] = []

    model_config = {"from_attributes": True}


# --- Stats ---

class StatsResponse(BaseModel):
    total_tasks: int
    active_tasks: int
    total_executions: int
    successful_executions: int
    failed_executions: int
    recent_logs: List[TaskLogResponse]
