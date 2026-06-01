import os
import glob
from config import is_safe_path, get_dir_size
from utils.logger import log_operation


# 清理目标路径
CLEAN_TARGETS = {
    "Windows临时文件": "C:/Windows/Temp",
    "用户临时文件": os.environ.get("TEMP", ""),
    "系统日志文件": "C:/Windows/Logs",
    "缩略图缓存": "C:/Users/*/AppData/Local/Microsoft/Windows/Explorer",
    "预读取文件": "C:/Windows/Prefetch",
    "内存转储文件": "C:/Windows/Minidump",
    "回收站": "C:/$Recycle.Bin",
    "浏览器缓存_Chrome": "C:/Users/*/AppData/Local/Google/Chrome/User Data/Default/Cache",
    "浏览器缓存_Edge": "C:/Users/*/AppData/Local/Microsoft/Edge/User Data/Default/Cache",
    "Windows更新缓存": "C:/Windows/SoftwareDistribution/Download",
    "系统错误报告": "C:/ProgramData/Microsoft/Windows/WER",
}


class Scanner:
    def __init__(self):
        self.results = []

    def scan(self, progress_callback=None):
        """扫描所有清理目标"""
        self.results = []
        targets = list(CLEAN_TARGETS.items())
        total = len(targets)

        for i, (category, pattern) in enumerate(targets):
            if progress_callback:
                progress_callback(i, total, pattern)

            try:
                paths = self._expand_pattern(pattern)
                for path in paths:
                    if is_safe_path(path):
                        size = get_dir_size(path)
                        if size > 0:
                            self.results.append({
                                "category": category,
                                "path": path,
                                "size": size,
                            })
            except Exception as e:
                log_operation("扫描错误", pattern, 0, str(e))

        return self.results

    def _expand_pattern(self, pattern):
        """展开通配符模式"""
        if "*" in pattern:
            expanded = glob.glob(pattern)
            return expanded if expanded else []
        return [pattern]
