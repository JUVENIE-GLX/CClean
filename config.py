"""项目共享配置和工具函数"""

import os

# 禁止删除的系统路径（统一定义，scanner/cleaner/analyzer 共用）
FORBIDDEN_PATHS = [
    "C:/Windows/System32",
    "C:/Windows/SysWOW64",
    "C:/Program Files",
    "C:/Program Files (x86)",
    "C:/Windows/WinSxS",
]


def is_safe_path(path: str) -> bool:
    """检查路径是否安全（不在禁止列表中）"""
    normalized = path.replace("\\", "/").lower()
    for forbidden in FORBIDDEN_PATHS:
        if normalized.startswith(forbidden.lower()):
            return False
    return True


def get_dir_size(path: str) -> int:
    """获取目录或文件的总大小（字节）"""
    total_size = 0
    try:
        if os.path.isfile(path):
            return os.path.getsize(path)
        for dirpath, _, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total_size += os.path.getsize(fp)
                except (OSError, PermissionError):
                    pass
    except (OSError, PermissionError):
        pass
    return total_size
