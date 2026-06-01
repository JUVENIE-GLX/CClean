import os
from datetime import datetime
from pathlib import Path
from utils.formatter import format_size

LOG_DIR = Path.home() / "AppData" / "Local" / "CClean" / "logs"
LOG_FILE = LOG_DIR / "cclean.log"


def _ensure_log_dir():
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def log_operation(op_type: str, file_path: str, file_size: int, result: str):
    """记录操作日志"""
    try:
        _ensure_log_dir()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        size_str = format_size(file_size)
        line = f"{timestamp} | {op_type} | {file_path} | {size_str} | {result}\n"

        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass


def get_logs() -> list[str]:
    """读取所有日志"""
    try:
        if not LOG_FILE.exists():
            return []
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            return f.readlines()
    except Exception:
        return []


def export_logs(target_path: str) -> bool:
    """导出日志到指定路径"""
    try:
        logs = get_logs()
        with open(target_path, "w", encoding="utf-8") as f:
            f.writelines(logs)
        return True
    except Exception:
        return False
