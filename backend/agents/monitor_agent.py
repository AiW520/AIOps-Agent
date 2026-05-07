import psutil
from typing import Dict, Any


class MonitorAgent:
    def __init__(self):
        self.name = "监控Agent"
        self.role = "负责实时监控系统资源状态"

    async def think(self, context: Dict[str, Any]) -> str:
        data = self.collect()
        return (
            f"系统监控数据:\n"
            f"CPU使用率: {data['cpu_percent']:.1f}%\n"
            f"内存使用率: {data['memory_percent']:.1f}% "
            f"({data['memory_used_gb']:.1f}GB / {data['memory_total_gb']:.1f}GB)\n"
            f"磁盘使用率: {data['disk_percent']:.1f}% "
            f"({data['disk_used_gb']:.1f}GB / {data['disk_total_gb']:.1f}GB)"
        )

    async def think_stream(self, context: Dict[str, Any]):
        data = self.collect()
        yield (
            f"CPU: {data['cpu_percent']:.1f}% | "
            f"内存: {data['memory_percent']:.1f}% | "
            f"磁盘: {data['disk_percent']:.1f}%"
        )

    def collect(self) -> dict:
        cpu_percent = psutil.cpu_percent(interval=0.5)

        memory = psutil.virtual_memory()
        memory_used_gb = memory.used / (1024 ** 3)
        memory_total_gb = memory.total / (1024 ** 3)
        memory_percent = memory.percent

        disk = psutil.disk_usage("/")
        disk_used_gb = disk.used / (1024 ** 3)
        disk_total_gb = disk.total / (1024 ** 3)
        disk_percent = disk.percent

        return {
            "cpu_percent": round(cpu_percent, 1),
            "memory_percent": round(memory_percent, 1),
            "memory_used_gb": round(memory_used_gb, 1),
            "memory_total_gb": round(memory_total_gb, 1),
            "disk_percent": round(disk_percent, 1),
            "disk_used_gb": round(disk_used_gb, 1),
            "disk_total_gb": round(disk_total_gb, 1),
        }


monitor_agent = MonitorAgent()
