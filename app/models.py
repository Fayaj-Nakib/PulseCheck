from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    tasks = relationship("Task", back_populates="owner")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    task_type = Column(String)       # http_ping | weather_fetch | cleanup
    target = Column(String, nullable=True)  # URL used by http_ping
    interval_seconds = Column(Integer, nullable=True)   # used when schedule_type = interval
    cron_expression = Column(String, nullable=True)     # used when schedule_type = cron
    schedule_type = Column(String, default="interval")  # interval | cron
    alert_email = Column(String, nullable=True)         # email to notify on failure
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="tasks")
    logs = relationship("TaskLog", back_populates="task", cascade="all, delete")


class TaskLog(Base):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    status = Column(String)   # success | failed
    message = Column(Text)
    executed_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", back_populates="logs")
