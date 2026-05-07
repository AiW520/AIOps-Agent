from typing import Dict, Any
from backend.agents.base import BaseAgent


class LogAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="日志分析Agent",
            role="你是一位资深的运维日志分析专家，擅长从系统日志中快速识别异常、错误和警告信息。"
        )

    def build_prompt(self, context: Dict[str, Any]) -> list:
        log_content = context.get("log_content", "")
        return [
            {
                "role": "system",
                "content": f"""{self.role}

你的任务：
1. 仔细分析提供的日志内容
2. 提取所有 ERROR、WARN、FATAL 级别的日志条目
3. 对每个错误进行分类（网络错误、磁盘错误、内存错误、应用错误、权限错误等）
4. 统计错误出现的频率
5. 识别日志中的关键时间点和事件序列
6. 输出结构化的错误摘要

请按以下JSON格式输出结果（只输出JSON，不要有其他内容）：
{{
    "summary": "日志的整体摘要描述",
    "errors": [
        {{
            "type": "错误类型",
            "message": "错误信息",
            "count": 出现次数,
            "severity": "ERROR/WARN/FATAL",
            "first_occurrence": "首次出现时间",
            "affected_component": "受影响的组件"
        }}
    ],
    "statistics": {{
        "total_errors": 错误总数,
        "error_types": ["类型列表"],
        "time_range": "日志时间范围"
    }}
}}"""
            },
            {
                "role": "user",
                "content": f"请分析以下日志内容：\n\n{log_content[:8000]}"
            }
        ]
