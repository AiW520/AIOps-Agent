from typing import Dict, Any
from backend.agents.base import BaseAgent


class SolutionAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="修复方案Agent",
            role="你是一位资深的运维修复专家，擅长根据故障根因生成安全、可执行的修复方案。"
        )

    def build_prompt(self, context: Dict[str, Any]) -> list:
        root_cause_analysis = context.get("root_cause_analysis", "")
        log_analysis = context.get("log_analysis", "")
        return [
            {
                "role": "system",
                "content": f"""{self.role}

你的任务：
1. 根据根因分析结果，生成具体的修复方案
2. 每个方案必须包含可执行的具体命令
3. 方案需要按优先级排序（紧急/高/中/低）
4. 提供回滚方案以防修复失败
5. 评估每个方案的风险等级

可用的命令类型：systemctl, docker, kubectl, ps, top, free, df, du, netstat, ss, curl, wget, grep, awk, sed, cat, tail, head, ls, find, chmod, chown, ping, kill

请按以下JSON格式输出结果（只输出JSON，不要有其他内容）：
{{
    "overview": "修复方案总览",
    "solutions": [
        {{
            "priority": "紧急/高/中/低",
            "title": "方案标题",
            "description": "方案详细描述",
            "commands": [
                {{
                    "command": "具体的命令行",
                    "target": "shell或docker",
                    "description": "该命令的作用",
                    "expected_result": "预期执行结果"
                }}
            ],
            "risk_level": "高/中/低",
            "rollback_commands": ["回滚命令"],
            "estimated_downtime": "预计停机时间"
        }}
    ],
    "precautions": ["执行前注意事项"]
}}"""
            },
            {
                "role": "user",
                "content": f"日志分析结果：\n{log_analysis}\n\n根因分析结果：\n{root_cause_analysis}\n\n请生成修复方案。"
            }
        ]
