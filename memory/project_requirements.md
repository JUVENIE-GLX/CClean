---
name: project-requirements
description: "CCLEAN - C盘智能清理优化器的核心需求、技术栈和开发规范"
metadata:
  type: project
  version: "1.0.0"
  last_updated: "2026-05-26"
---

## 项目目标
构建 Windows 桌面 GUI 应用，一键清理 C 盘垃圾、识别大文件并转移、自动检测可优化项，打包为独立 .exe。

## UI 设计
采用深蓝科技风设计：
- 背景色：#0a0a1a
- 侧边栏：#0f0f23
- 卡片背景：#141932
- 强调色：#64b5f6
- 窗口标题：CCLEAN

## 核心原则
- **安全性第一**：任何情况下都不能误删重要文件导致系统无法使用

## 技术栈
- Python 3.12+ / CustomTkinter / matplotlib / psutil / PyInstaller

## 运行说明
```bash
# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py

# 打包为exe
python build.py
```

## 安全约束
- 绝对禁止删除：System32、SysWOW64、Program Files、AppData/Roaming（除缓存）
- 删除前必须确认，优先移至回收站
- 文件转移先复制成功再删除原文件
- 转移后创建符号链接保持原路径可访问

**Why:** 用户需要一个安全可靠的 C 盘清理工具，避免误删系统文件导致系统崩溃。

**How to apply:** 实现任何删除/转移功能时，必须检查路径是否在禁止列表中，并提供确认对话框。

## 项目结构
```
CClean/
├── main.py              # 程序入口
├── config.py            # 配置文件
├── build.py             # 打包脚本
├── build.spec           # PyInstaller 配置
├── requirements.txt     # 依赖列表
├── README.md            # 项目文档
├── LICENSE              # MIT 许可证
├── .gitignore           # Git 忽略文件
├── assets/
│   └── icon.ico         # 应用图标
├── gui/                 # GUI 模块
│   ├── main_window.py
│   ├── dashboard_panel.py
│   ├── scan_panel.py
│   ├── file_panel.py
│   ├── optimize_panel.py
│   ├── log_panel.py
│   └── progress_bar.py
├── core/                # 核心逻辑
│   ├── scanner.py
│   ├── cleaner.py
│   ├── analyzer.py
│   └── mover.py
├── utils/               # 工具模块
│   ├── admin.py
│   ├── formatter.py
│   └── logger.py
└── memory/              # 记忆文档
```

## 版本
- 当前版本：1.0.0
- 发布日期：2026-05-26
- 许可证：MIT License
