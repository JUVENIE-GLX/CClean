---
name: feedback-auto-close-test
description: "程序测试后自动关闭，不要让用户手动关"
metadata:
  type: feedback
---

程序测试运行后要自动关闭，不要留着窗口。

**Why:** 用户不希望每次测试后还要手动关闭窗口。

**How to apply:** 运行 GUI 程序测试时，用 `timeout` 或其他方式确保程序在验证完成后自动退出，而非等待超时。
