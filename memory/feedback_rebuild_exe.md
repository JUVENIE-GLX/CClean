---
name: feedback-rebuild-exe
description: "代码更新后必须同步重新打包可执行文件"
metadata:
  type: feedback
---

每次代码更新完成后，必须重新打包生成可执行文件（dist/C盘智能清理器.exe）。

**Why:** 用户希望可执行文件始终与代码保持同步，不需要额外提醒。

**How to apply:** 每次修改完代码并测试通过后，运行 `python -m PyInstaller build.spec --clean` 重新打包。
