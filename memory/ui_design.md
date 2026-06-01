---
name: ui-design
description: "CCLEAN UI 设计：暮光暖橙主题 + Minimal Cards 仪表盘布局"
metadata:
  type: project
  version: "3.0.0"
  last_updated: "2026-05-27"
---

## 设计方案

v3.0 使用暮光暖橙（warm_sunset）作为默认深色主题，可切换极简白净（minimal_white）。

## 主题一：暮光暖橙（默认）

| 元素 | 颜色 |
|------|------|
| 背景色 | #1a1210 |
| 侧边栏 | #221814 |
| 卡片背景 | #2d1f18 |
| 边框 | #3d2a1e |
| 强调色 | #ff8a65 |
| 强调悬停 | #ff9e80 |
| 危险 | #e53935 |
| 成功 | #a5d6a7 |
| 警告 | #ffb74d |
| 文本 | #e8d5c4 |
| 次要文本 | #8d6e63 |

## 主题二：极简白净

| 元素 | 颜色 |
|------|------|
| 背景色 | #f5f5f7 |
| 侧边栏 | #eaeaec |
| 卡片背景 | #ffffff |
| 边框 | #d2d2d7 |
| 强调色 | #0071e3 |
| 文本 | #1d1d1f |
| 次要文本 | #86868b |

## 仪表盘布局（Minimal Cards）

- 3 个统计项合并在一个圆角卡片容器内，左右排列
- 进度条和饼图左右并排（grid 布局）
- 底部快捷操作按钮区
- 统一 corner_radius=16
- 字体统一使用 "Microsoft YaHei UI"（非"微软雅黑"，修复乱码）

## 实现方式

- 主题配置：`themes.py`
- 主题切换：`gui/main_window.py` → `_toggle_theme()`, `_apply_theme()`
- 各面板通过 `refresh_theme()` 方法响应主题变化
- 所有颜色从 `self.main_window.XXX` 动态读取

**Why:** 用户偏好暖色调质感设计，Minimal Cards 从 4 个候选方案中选出。

**How to apply:** 新增 UI 组件保持圆角 16、卡片式布局、暖色调配色，字体用 "Microsoft YaHei UI"。
