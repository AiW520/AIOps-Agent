import json
import uuid
from typing import AsyncGenerator, Dict, Any
from backend.agents.log_agent import LogAgent
from backend.agents.root_cause_agent import RootCauseAgent
from backend.agents.solution_agent import SolutionAgent
from backend.agents.execution_agent import execution_agent
from backend.agents.monitor_agent import monitor_agent


class CoordinatorAgent:
    def __init__(self):
        self.name = "主控调度Agent"
        self.log_agent = LogAgent()
        self.root_cause_agent = RootCauseAgent()
        self.solution_agent = SolutionAgent()
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    async def analyze_stream(self, log_content: str) -> AsyncGenerator[dict, None]:
        session_id = str(uuid.uuid4())
        session_data = {
            "session_id": session_id,
            "log_content": log_content,
            "log_analysis": "",
            "root_cause_analysis": "",
            "solution_analysis": "",
            "errors": [],
            "root_causes": [],
            "solutions": [],
            "steps": [],
        }
        self.active_sessions[session_id] = session_data

        # ========== Step 1: 日志分析 ==========
        step = {
            "agent": "日志分析Agent",
            "status": "running",
            "content": "",
            "timestamp": None
        }
        session_data["steps"].append(step)
        yield {"type": "step_start", "agent": "日志分析Agent", "session_id": session_id}

        log_result = ""
        async for token in self.log_agent.think_stream({"log_content": log_content}):
            log_result += token
            yield {"type": "token", "agent": "日志分析Agent", "content": token, "session_id": session_id}

        session_data["log_analysis"] = log_result
        step["status"] = "completed"
        step["content"] = log_result
        yield {"type": "step_complete", "agent": "日志分析Agent", "content": log_result, "session_id": session_id}

        try:
            log_json = self._extract_json(log_result)
            session_data["errors"] = log_json.get("errors", [])
        except Exception:
            session_data["errors"] = [{"type": "解析错误", "message": log_result[:200]}]

        # ========== Step 2: 故障定位 ==========
        step = {
            "agent": "故障定位Agent",
            "status": "running",
            "content": "",
            "timestamp": None
        }
        session_data["steps"].append(step)
        yield {"type": "step_start", "agent": "故障定位Agent", "session_id": session_id}

        root_cause_result = ""
        async for token in self.root_cause_agent.think_stream({
            "log_analysis": log_result,
            "log_content": log_content
        }):
            root_cause_result += token
            yield {"type": "token", "agent": "故障定位Agent", "content": token, "session_id": session_id}

        session_data["root_cause_analysis"] = root_cause_result
        step["status"] = "completed"
        step["content"] = root_cause_result
        yield {"type": "step_complete", "agent": "故障定位Agent", "content": root_cause_result, "session_id": session_id}

        try:
            rc_json = self._extract_json(root_cause_result)
            session_data["root_causes"] = rc_json.get("root_causes", [])
        except Exception:
            session_data["root_causes"] = [{"cause": root_cause_result[:200]}]

        # ========== Step 3: 修复方案 ==========
        step = {
            "agent": "修复方案Agent",
            "status": "running",
            "content": "",
            "timestamp": None
        }
        session_data["steps"].append(step)
        yield {"type": "step_start", "agent": "修复方案Agent", "session_id": session_id}

        solution_result = ""
        async for token in self.solution_agent.think_stream({
            "log_analysis": log_result,
            "root_cause_analysis": root_cause_result
        }):
            solution_result += token
            yield {"type": "token", "agent": "修复方案Agent", "content": token, "session_id": session_id}

        session_data["solution_analysis"] = solution_result
        step["status"] = "completed"
        step["content"] = solution_result
        yield {"type": "step_complete", "agent": "修复方案Agent", "content": solution_result, "session_id": session_id}

        try:
            sol_json = self._extract_json(solution_result)
            session_data["solutions"] = sol_json.get("solutions", [])
        except Exception:
            session_data["solutions"] = []

        yield {"type": "analysis_complete", "session_id": session_id, "data": {
            "session_id": session_id,
            "errors": session_data["errors"],
            "root_causes": session_data["root_causes"],
            "solutions": session_data["solutions"],
            "log_content": log_content,
        }}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        return self.active_sessions.get(session_id, {})

    def execute_command(self, session_id: str, command: str, target: str = "shell") -> dict:
        stdout, stderr, exit_code, success = execution_agent.execute(command, target)
        return {
            "command": command,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": exit_code,
            "success": success,
            "target": target,
        }

    def get_monitor_data(self) -> dict:
        return monitor_agent.collect()

    def get_docker_containers(self) -> list:
        return execution_agent.get_docker_containers()

    def get_docker_logs(self, container_name: str, tail: int = 100) -> str:
        return execution_agent.get_docker_logs(container_name, tail)

    def restart_docker_container(self, container_name: str) -> dict:
        stdout, stderr, exit_code, success = execution_agent.restart_docker_container(container_name)
        return {
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": exit_code,
            "success": success,
        }

    @staticmethod
    def _extract_json(text: str) -> dict:
        text = text.strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start:end + 1])
        return {}


coordinator = CoordinatorAgent()
