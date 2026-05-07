from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class LogInput(BaseModel):
    content: str = Field(..., description="日志内容")
    source: str = Field(default="manual", description="日志来源: manual / upload")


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
    session_id: str
    command: str
    target: str = Field(default="shell", description="shell / docker")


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
