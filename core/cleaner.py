import os
import shutil
from config import is_safe_path
from utils.logger import log_operation

try:
    from send2trash import send2trash
except ImportError:
    send2trash = None


class Cleaner:
    def __init__(self):
        self.stats = {"deleted": 0, "failed": 0, "freed": 0}

    def clean(self, items, progress_callback=None):
        """清理选中的项目"""
        self.stats = {"deleted": 0, "failed": 0, "freed": 0}
        total = len(items)

        for i, item in enumerate(items):
            if progress_callback:
                progress_callback(i, total)

            try:
                freed = self._clean_item(item)
                self.stats["freed"] += freed
                self.stats["deleted"] += 1
                log_operation("清理", item["path"], freed, "成功")
            except Exception as e:
                self.stats["failed"] += 1
                log_operation("清理", item["path"], 0, f"失败: {e}")

        return self.stats

    def _clean_item(self, item):
        """清理单个项目"""
        path = item["path"]

        if not is_safe_path(path):
            raise ValueError("禁止删除该路径")

        size = item["size"]
        if os.path.isfile(path) or os.path.isdir(path):
            if send2trash:
                send2trash(path)
            elif os.path.isfile(path):
                os.remove(path)
            else:
                shutil.rmtree(path, ignore_errors=True)
        return size
