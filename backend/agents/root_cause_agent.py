from typing import Dict, Any
from backend.agents.base import BaseAgent


class RootCauseAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="故障定位Agent",
            role="你是一位资深的系统故障诊断专家，擅长根据错误日志和系统状态追溯问题的根本原因。"
        )

    def build_prompt(self, context: Dict[str, Any]) -> list:
        log_analysis = context.get("log_analysis", "")
        return [
            {
                "role": "system",
                "content": f"""{self.role}

你的任务：
1. 根据日志分析结果，深入追查故障的根本原因
2. 结合系统架构知识，分析错误之间的因果关系
3. 对每个根因给出置信度评分（0-100）
4. 提供验证方法，帮助确认根因

请按以下JSON格式输出结果（只输出JSON，不要有其他内容）：
{{
    "analysis": "根因分析概述",
    "root_causes": [
        {{
            "cause": "根本原因描述",
            "confidence": 置信度(0-100),
            "evidence": ["支持该根因的证据"],
            "affected_scope": "影响范围",
            "cascade_effects": ["连锁影响"],
            "verification_method": "验证方法"
        }}
    ],
    "dependency_graph": "错误之间的依赖关系描述"
}}"""
            },
            {
                "role": "user",
                "content": f"根据以下日志分析结果，定位故障根本原因：\n\n{log_analysis}"
            }
        ]
