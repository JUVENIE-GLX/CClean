import os
import shutil
from pathlib import Path
from utils.logger import log_operation


# 排除的系统路径
EXCLUDE_PATHS = [
    "C:/Windows/System32",
    "C:/Windows/SysWOW64",
    "C:/Program Files",
    "C:/Program Files (x86)",
    "C:/Windows/WinSxS",
]

# 大文件类型分类
FILE_CATEGORIES = {
    "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
    "安装包": [".exe", ".msi"],
    "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "镜像文件": [".iso", ".img"],
    "文档": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"],
}


class LargeFileMover:
    def __init__(self):
        self.files = []

    def scan_large_files(self, threshold_mb=100, progress_callback=None):
        """扫描C盘大文件"""
        self.files = []
        threshold = threshold_mb * 1024 * 1024
        scanned = 0

        for root, dirs, files in os.walk("C:/"):
            # 跳过排除路径
            if self._should_exclude(root):
                dirs.clear()
                continue

            for name in files:
                scanned += 1
                if scanned % 100 == 0 and progress_callback:
                    progress_callback(scanned, scanned + 1000, root)

                try:
                    filepath = os.path.join(root, name)
                    size = os.path.getsize(filepath)

                    if size >= threshold:
                        stat = os.stat(filepath)
                        category = self._get_category(name)

                        self.files.append({
                            "name": name,
                            "path": filepath,
                            "size": size,
                            "modified": stat.st_mtime,
                            "category": category,
                        })
                except (OSError, PermissionError):
                    pass

        # 按大小排序
        self.files.sort(key=lambda x: x["size"], reverse=True)
        return self.files

    def move_files(self, files, target_dir, progress_callback=None):
        """移动文件到目标目录"""
        moved = 0
        freed = 0
        total = len(files)

        for i, file in enumerate(files):
            if progress_callback:
                progress_callback(i, total)

            try:
                self._move_single_file(file, target_dir)
                moved += 1
                freed += file["size"]
                log_operation("转移", file["path"], file["size"], "成功")
            except Exception as e:
                log_operation("转移", file["path"], file["size"], f"失败: {e}")

        return {"moved": moved, "freed": freed}

    def _move_single_file(self, file, target_dir):
        """移动单个文件"""
        source = file["path"]
        target = os.path.join(target_dir, file["name"])

        # 如果目标已存在，添加序号
        counter = 1
        while os.path.exists(target):
            name, ext = os.path.splitext(file["name"])
            target = os.path.join(target_dir, f"{name}_{counter}{ext}")
            counter += 1

        # 先复制，确认成功后再删除原文件
        shutil.copy2(source, target)
        os.remove(source)

        # 创建符号链接保持原路径可访问
        try:
            os.symlink(target, source)
        except OSError:
            pass  # 符号链接创建失败不影响主流程

    def _should_exclude(self, path):
        """检查是否应排除该路径"""
        path = path.replace("\\", "/")
        for exclude in EXCLUDE_PATHS:
            if path.startswith(exclude):
                return True
        return False

    def _get_category(self, filename):
        """获取文件类别"""
        ext = os.path.splitext(filename)[1].lower()
        for category, extensions in FILE_CATEGORIES.items():
            if ext in extensions:
                return category
        return "其他"
