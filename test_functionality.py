#!/usr/bin/env python3
"""测试核心功能"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_formatter():
    """测试格式化工具"""
    from utils.formatter import format_size

    print("测试 format_size...")
    assert format_size(1024) == "1.0 KB"
    assert format_size(1024 * 1024) == "1.0 MB"
    assert format_size(1024 * 1024 * 1024) == "1.00 GB"
    print("[OK] format_size")

def test_scanner():
    """测试扫描器"""
    from core.scanner import Scanner

    print("测试 Scanner...")
    scanner = Scanner()
    # 只测试初始化，不执行实际扫描
    assert scanner.results == []
    print("[OK] Scanner")

def test_cleaner():
    """测试清理器"""
    from core.cleaner import Cleaner

    print("测试 Cleaner...")
    cleaner = Cleaner()
    assert cleaner.stats == {"deleted": 0, "failed": 0, "freed": 0}
    print("[OK] Cleaner")

def test_analyzer():
    """测试分析器"""
    from core.analyzer import SystemAnalyzer

    print("测试 SystemAnalyzer...")
    analyzer = SystemAnalyzer()
    # 只测试初始化，不执行实际分析
    assert analyzer.results == []
    print("[OK] SystemAnalyzer")

def test_mover():
    """测试移动器"""
    from core.mover import LargeFileMover

    print("测试 LargeFileMover...")
    mover = LargeFileMover()
    assert mover.files == []
    print("[OK] LargeFileMover")

def main():
    """运行所有测试"""
    print("开始功能测试...\n")

    try:
        test_formatter()
        test_scanner()
        test_cleaner()
        test_analyzer()
        test_mover()
        print("\n所有测试通过!")
    except Exception as e:
        print(f"\n测试失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
