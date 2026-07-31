from datetime import datetime
from typing import List
from uuid import UUID

from pydantic import BaseModel, Field

from backend.config import MAX_LOG_INPUT_CHARS


class LogInput(BaseModel):
    content: str = Field(..., min_length=1, max_length=MAX_LOG_INPUT_CHARS, description="日志内容")
    source: str = Field(default="manual", pattern="^(manual|upload)$", description="日志来源")


class AgentStep(BaseModel):
    agent_name: str
    status: str = "pending"
    content: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)


class AnalysisResult(BaseModel):
    session_id: str
    log_summary: str = ""
    errors: List[str] = Field(default_factory=list)
    root_causes: List[str] = Field(default_factory=list)
    solutions: List[dict] = Field(default_factory=list)
    agent_steps: List[AgentStep] = Field(default_factory=list)


class CommandExecute(BaseModel):
    session_id: UUID
    command: str = Field(..., min_length=1, max_length=4096)
    target: str = Field(default="shell", pattern="^(shell|docker)$", description="shell / docker")


class ExecuteResult(BaseModel):
    command: str
    stdout: str
    stderr: str
    exit_code: int
    success: bool


class MonitorData(BaseModel):
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float


class HistoryRecord(BaseModel):
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    log_preview: str
    error_count: int
    solution_count: int
