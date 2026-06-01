#!/usr/bin/env python3
"""测试所有模块导入"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试所有模块导入"""
    print("测试模块导入...")

    try:
        from utils.admin import is_admin, request_admin
        print("[OK] utils.admin")
    except Exception as e:
        print(f"[FAIL] utils.admin: {e}")

    try:
        from utils.formatter import format_size
        print("[OK] utils.formatter")
    except Exception as e:
        print(f"[FAIL] utils.formatter: {e}")

    try:
        from utils.logger import log_operation, get_logs, export_logs
        print("[OK] utils.logger")
    except Exception as e:
        print(f"[FAIL] utils.logger: {e}")

    try:
        from core.scanner import Scanner
        print("[OK] core.scanner")
    except Exception as e:
        print(f"[FAIL] core.scanner: {e}")

    try:
        from core.cleaner import Cleaner
        print("[OK] core.cleaner")
    except Exception as e:
        print(f"[FAIL] core.cleaner: {e}")

    try:
        from core.analyzer import SystemAnalyzer
        print("[OK] core.analyzer")
    except Exception as e:
        print(f"[FAIL] core.analyzer: {e}")

    try:
        from core.mover import LargeFileMover
        print("[OK] core.mover")
    except Exception as e:
        print(f"[FAIL] core.mover: {e}")

    try:
        import customtkinter
        print("[OK] customtkinter")
    except Exception as e:
        print(f"[FAIL] customtkinter: {e}")

    try:
        import matplotlib
        print("[OK] matplotlib")
    except Exception as e:
        print(f"[FAIL] matplotlib: {e}")

    try:
        import psutil
        print("[OK] psutil")
    except Exception as e:
        print(f"[FAIL] psutil: {e}")

    try:
        import send2trash
        print("[OK] send2trash")
    except Exception as e:
        print(f"[FAIL] send2trash: {e}")

    print("\n测试完成!")

if __name__ == "__main__":
    test_imports()
