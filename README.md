# CCLEAN

Windows 桌面 GUI 应用，帮助用户一键清理 C 盘垃圾、识别大文件并转移、自动检测可优化项。

## 功能特性

1. **磁盘空间仪表盘** - 显示 C 盘总容量、已用空间、剩余空间，饼图可视化
2. **智能扫描** - 扫描临时文件、缓存、日志、回收站等垃圾文件
3. **垃圾清理** - 一键清理选中的垃圾文件，支持移至回收站
4. **大文件管理** - 扫描大文件并转移到其他磁盘，自动创建符号链接
5. **优化建议** - 检测休眠文件、Windows.old、还原点等可优化项
6. **操作日志** - 记录所有操作，支持导出

## 安全机制

- **路径保护**：禁止删除 System32、Program Files 等系统关键路径
- **操作确认**：所有删除操作前必须确认
- **回收站**：优先移至回收站而非直接删除
- **符号链接**：转移文件后创建符号链接保持原路径可访问

## 安装

### 系统要求
- Windows 10/11
- Python 3.12+
- 至少 100MB 可用空间

### 安装依赖
```bash
pip install -r requirements.txt
```

国内镜像加速：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 运行程序
```bash
python main.py
```

程序需要管理员权限，首次运行会自动请求提权。

### 打包为 EXE
```bash
python build.py
```
打包完成后，可执行文件位于 `dist/C盘智能清理器.exe`

## 使用说明

### 仪表盘
- 显示 C 盘空间使用情况
- 点击刷新按钮更新数据

### 智能扫描
1. 点击"开始扫描"
2. 等待扫描完成
3. 勾选要清理的项目
4. 点击"清理选中"并确认

### 大文件管理
1. 设置文件大小阈值（默认 100MB）
2. 点击"扫描大文件"
3. 选择要转移的文件
4. 选择目标磁盘
5. 点击"转移选中"

### 优化建议
- 查看检测到的优化项
- 注意风险等级（绿色=安全，黄色=中等，红色=高风险）
- 点击"执行"应用优化

### 操作日志
- 查看所有操作记录
- 点击"导出日志"保存为 TXT 文件

## 项目结构

```
CClean/
├── main.py              # 程序入口
├── config.py            # 配置文件
├── build.py             # 打包脚本
├── requirements.txt     # 依赖列表
├── assets/
│   └── icon.ico         # 应用图标
├── gui/                 # GUI 模块
│   ├── main_window.py   # 主窗口
│   ├── dashboard_panel.py
│   ├── scan_panel.py
│   ├── file_panel.py
│   ├── optimize_panel.py
│   ├── log_panel.py
│   └── progress_bar.py
├── core/                # 核心逻辑
│   ├── scanner.py       # 磁盘扫描
│   ├── cleaner.py       # 垃圾清理
│   ├── analyzer.py      # 优化分析
│   └── mover.py         # 大文件转移
└── utils/               # 工具模块
    ├── admin.py         # 管理员权限
    ├── formatter.py     # 格式化工具
    └── logger.py        # 日志记录
```

## 技术栈

- Python 3.12+
- CustomTkinter 5.2.2
- matplotlib 3.10.9
- psutil 7.2.2
- send2trash 2.1.0
- Pillow 12.2.0
- PyInstaller 6.20.0

## 常见问题

**Q: 程序需要管理员权限吗？**
A: 是的，需要管理员权限才能访问系统文件和执行清理操作。

**Q: 程序会删除重要文件吗？**
A: 不会。程序禁止删除系统关键路径，删除前必须确认，优先移至回收站。

**Q: 依赖安装失败怎么办？**
A: 使用国内镜像：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

**Q: 程序启动失败怎么办？**
A: 检查是否以管理员权限运行、Python 版本是否为 3.12+、依赖是否安装完整。

## 更新日志

### v1.0.0 (2026-05-26)
- 初始版本发布
- 实现所有核心功能
- PyInstaller 打包支持

## 路线图

### v1.1.0 (计划中)
- 定时清理功能
- 系统托盘图标
- 多语言支持
- 文件预览功能

### v1.2.0 (计划中)
- 云同步功能
- 插件系统
- 自定义规则

## 贡献

欢迎贡献代码！请遵循以下流程：
1. Fork 项目
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 创建 Pull Request

代码规范：遵循 PEP 8，添加必要注释，编写单元测试。

## 许可证

MIT License
