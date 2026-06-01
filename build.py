#!/usr/bin/env python3
"""PyInstaller打包脚本"""

import subprocess
import sys
import os


def build():
    """执行打包"""
    print("开始打包...")

    # 确保在项目目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "build.spec",
    ]

    try:
        subprocess.run(cmd, check=True)
        print("\n打包成功!")
        print("可执行文件位于: dist/C盘智能清理器.exe")
    except subprocess.CalledProcessError as e:
        print(f"\n打包失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    build()
