import os
import subprocess
from pathlib import Path
from config import get_dir_size
from utils.formatter import format_size
from utils.logger import log_operation


# 优化检测项
OPTIMIZATION_CHECKS = [
    {
        "name": "休眠文件",
        "desc": "hiberfil.sys通常占C盘4-8GB",
        "check_type": "hiberfil",
        "action": "powercfg /hibernate off",
        "action_text": "关闭休眠",
        "risk": "低风险",
        "risk_desc": "关闭后无法从休眠恢复",
    },
    {
        "name": "Windows.old文件夹",
        "desc": "系统升级残留，可安全删除",
        "check_type": "windows_old",
        "action": "rd /s /q C:\\Windows.old",
        "action_text": "删除",
        "risk": "低风险",
        "risk_desc": "删除后无法回滚系统",
    },
    {
        "name": "系统还原点",
        "desc": "旧还原点可能占用大量空间",
        "check_type": "restore_points",
        "action": "vssadmin delete shadows /for=C: /oldest /quiet",
        "action_text": "清理旧还原点",
        "risk": "低风险",
        "risk_desc": "保留最新还原点",
    },
    {
        "name": "虚拟内存位置",
        "desc": "页面文件建议移至非C盘",
        "check_type": "pagefile",
        "action": None,
        "action_text": "查看设置",
        "risk": "低风险",
        "risk_desc": "需手动修改系统设置",
    },
]


class SystemAnalyzer:
    def __init__(self):
        self.results = []

    def analyze(self):
        """执行所有优化检测"""
        self.results = []

        for check in OPTIMIZATION_CHECKS:
            try:
                result = self._check_item(check)
                self.results.append(result)
            except Exception as e:
                log_operation("检测错误", check["name"], 0, str(e))

        return self.results

    def _check_item(self, check):
        """检测单个优化项"""
        check_type = check["check_type"]
        result = {
            "name": check["name"],
            "desc": check["desc"],
            "risk": check["risk"],
            "risk_desc": check["risk_desc"],
            "action": check["action"],
            "action_text": check["action_text"],
            "space": None,
            "available": False,
        }

        if check_type == "hiberfil":
            size = self._check_hiberfil()
            if size > 0:
                result["space"] = format_size(size)
                result["available"] = True

        elif check_type == "windows_old":
            size = self._check_windows_old()
            if size > 0:
                result["space"] = format_size(size)
                result["available"] = True

        elif check_type == "restore_points":
            size = self._check_restore_points()
            if size > 0:
                result["space"] = format_size(size)
                result["available"] = True

        elif check_type == "pagefile":
            location = self._check_pagefile()
            if location and location.startswith("C:"):
                result["space"] = "建议迁移"
                result["available"] = True

        return result

    def _check_hiberfil(self):
        """检查休眠文件"""
        hiberfil = Path("C:/hiberfil.sys")
        if hiberfil.exists():
            try:
                return hiberfil.stat().st_size
            except (OSError, PermissionError):
                pass
        return 0

    def _check_windows_old(self):
        """检查Windows.old"""
        win_old = Path("C:/Windows.old")
        if win_old.exists():
            return get_dir_size(str(win_old))
        return 0

    def _check_restore_points(self):
        """检查还原点大小"""
        try:
            result = subprocess.run(
                ["powershell", "-Command",
                 "(Get-CimInstance -ClassName Win32_ShadowCopy | Measure-Object -Property Win32_ShadowCopy -Sum).Sum"],
                capture_output=True, text=True, timeout=30
            )
            # PowerShell 返回字节数
            output = result.stdout.strip()
            if output and output.isdigit():
                return int(output)

            # 回退：用 vssadmin 列出数量，每估算 1GB
            result = subprocess.run(
                ["vssadmin", "list", "shadows"],
                capture_output=True, text=True, timeout=30
            )
            count = result.stdout.count("Shadow Copy ID")
            return count * 1 * 1024 * 1024 * 1024 if count > 0 else 0
        except Exception:
            return 0

    def _check_pagefile(self):
        """检查页面文件位置（使用 PowerShell 替代已弃用的 wmic）"""
        try:
            result = subprocess.run(
                ["powershell", "-Command",
                 "(Get-CimInstance -ClassName Win32_PageFileSetting | Select-Object -ExpandProperty Name)"],
                capture_output=True, text=True, timeout=30
            )
            output = result.stdout.strip()
            if output:
                return output.split()[0]
        except Exception:
            pass

        # 回退：尝试 wmic
        try:
            result = subprocess.run(
                ["wmic", "pagefile", "get", "name"],
                capture_output=True, text=True, timeout=30
            )
            lines = result.stdout.strip().split("\n")
            for line in lines[1:]:
                line = line.strip()
                if line:
                    return line.split()[0] if line.split() else None
        except Exception:
            pass
        return None

    def execute(self, item):
        """执行优化操作"""
        action = item.get("action")
        if not action:
            return {"success": False, "error": "无可用操作"}

        try:
            result = subprocess.run(
                action, shell=True, capture_output=True, text=True, timeout=300
            )
            if result.returncode == 0:
                log_operation("优化", item["name"], 0, "成功")
                return {"success": True}
            else:
                log_operation("优化", item["name"], 0, f"失败: {result.stderr}")
                return {"success": False, "error": result.stderr}
        except Exception as e:
            log_operation("优化", item["name"], 0, f"异常: {e}")
            return {"success": False, "error": str(e)}
