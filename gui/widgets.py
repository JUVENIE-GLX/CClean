# -*- coding: utf-8 -*-
"""共享 UI 组件 — 消除各面板间的重复代码"""
import customtkinter as ctk
import time
import threading


def create_card(parent, mw, **kwargs):
    """创建标准卡片 Frame（圆角16、带边框）"""
    defaults = dict(
        fg_color=mw.CARD_COLOR,
        border_color=mw.BORDER_COLOR,
        border_width=1,
        corner_radius=16,
    )
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def create_control_card(parent, mw):
    """创建控制区域卡片，返回 (card, inner) 元组"""
    card = create_card(parent, mw)
    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.pack(fill="x", padx=24, pady=18)
    return card, inner


def create_page_title(parent, mw, text):
    """创建统一风格的页面标题"""
    return ctk.CTkLabel(
        parent, text=text,
        font=("Microsoft YaHei UI", 24, "bold"),
        text_color=mw.TEXT_COLOR,
    )


def create_action_button(parent, mw, text, color_type="accent", command=None, **kwargs):
    """创建统一风格的操作按钮

    color_type: "accent" | "danger" | "success" | "warning"
    """
    color_map = {
        "accent":  (mw.ACCENT_COLOR,  mw.ACCENT_HOVER,  "#000000"),
        "danger":  (mw.DANGER_COLOR,  mw.DANGER_HOVER,  "#ffffff"),
        "success": (mw.SUCCESS_COLOR, mw.SUCCESS_HOVER, "#000000"),
        "warning": (mw.WARNING_COLOR, "#ffb74d",        "#000000"),
    }
    fg, hover, tc = color_map.get(color_type, color_map["accent"])

    defaults = dict(
        font=("Microsoft YaHei UI", 13),
        fg_color=fg,
        hover_color=hover,
        text_color=tc,
        height=40,
        corner_radius=8,
        command=command,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(parent, text=text, **defaults)


def create_progress_section(parent, mw, initial_text=""):
    """创建进度条+标签区域，返回 (card, bar, label) 三元组"""
    card = create_card(parent, mw)
    bar = ctk.CTkProgressBar(
        card, height=12,
        progress_color=mw.ACCENT_COLOR,
        fg_color=mw.ITEM_BG,
    )
    bar.pack(fill="x", padx=24, pady=(20, 10))
    bar.set(0)

    label = ctk.CTkLabel(
        card, text=initial_text,
        font=("Microsoft YaHei UI", 11), text_color=mw.TEXT_DIM,
    )
    label.pack(anchor="w", padx=24, pady=(0, 20))
    return card, bar, label


def create_result_item(parent, mw, name, path, size_text, cb_var, cb_default=True):
    """创建结果列表项，返回 (frame, checkbox) 元组"""
    item_frame = ctk.CTkFrame(
        parent,
        fg_color=mw.ITEM_BG,
        border_color=mw.BORDER_COLOR,
        border_width=1,
        corner_radius=8,
    )
    item_frame.pack(fill="x", pady=5)

    inner = ctk.CTkFrame(item_frame, fg_color="transparent")
    inner.pack(fill="x", padx=16, pady=12)

    cb = ctk.CTkCheckBox(
        inner, text="",
        font=("Microsoft YaHei UI", 11),
        fg_color=mw.ACCENT_COLOR,
        variable=cb_var,
        width=20,
    )
    cb.pack(side="left")

    info_frame = ctk.CTkFrame(inner, fg_color="transparent")
    info_frame.pack(side="left", fill="x", expand=True, padx=12)

    name_label = ctk.CTkLabel(
        info_frame, text=name,
        font=("Microsoft YaHei UI", 12),
        text_color=mw.TEXT_COLOR,
    )
    name_label.pack(anchor="w")

    path_label = ctk.CTkLabel(
        info_frame, text=path,
        font=("Microsoft YaHei UI", 10),
        text_color=mw.PATH_TEXT,
    )
    path_label.pack(anchor="w")

    size_label = ctk.CTkLabel(
        inner, text=size_text,
        font=("Consolas", 13, "bold"),
        text_color=mw.ACCENT_COLOR,
    )
    size_label.pack(side="right")

    return item_frame, cb


def show_confirm_dialog(parent, mw, title, message, confirm_text="确认", confirm_color_type="danger", on_confirm=None):
    """显示确认对话框

    confirm_color_type: "accent" | "danger" | "success" | "warning"
    """
    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.geometry("400x200")
    dialog.transient(parent.winfo_toplevel())
    dialog.grab_set()
    dialog.configure(fg_color=mw.BG_COLOR)

    dialog.update_idletasks()
    x = parent.winfo_toplevel().winfo_x() + (parent.winfo_toplevel().winfo_width() - 400) // 2
    y = parent.winfo_toplevel().winfo_y() + (parent.winfo_toplevel().winfo_height() - 200) // 2
    dialog.geometry(f"+{x}+{y}")

    msg = ctk.CTkLabel(
        dialog, text=message,
        font=("Microsoft YaHei UI", 14),
        text_color=mw.TEXT_COLOR,
    )
    msg.pack(pady=30)

    btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
    btn_frame.pack()

    color_map = {
        "accent":  (mw.ACCENT_COLOR,  mw.ACCENT_HOVER,  "#000000"),
        "danger":  (mw.DANGER_COLOR,  mw.DANGER_HOVER,  "#ffffff"),
        "success": (mw.SUCCESS_COLOR, mw.SUCCESS_HOVER, "#000000"),
        "warning": (mw.WARNING_COLOR, "#ffb74d",        "#000000"),
    }
    fg, hover, tc = color_map.get(confirm_color_type, color_map["danger"])

    def confirm():
        dialog.destroy()
        if on_confirm:
            on_confirm()

    ctk.CTkButton(
        btn_frame, text=confirm_text,
        fg_color=fg, hover_color=hover, text_color=tc,
        command=confirm,
    ).pack(side="left", padx=10)

    ctk.CTkButton(
        btn_frame, text="取消",
        fg_color=mw.BORDER_COLOR, hover_color=mw.TEXT_DIM, text_color=mw.TEXT_COLOR,
        command=dialog.destroy,
    ).pack(side="left", padx=10)


def run_in_thread(widget, target, on_done=None, on_error=None):
    """在线程中执行任务，完成后回调到主线程

    - 自动捕获异常
    - on_done(result) 在主线程执行
    - on_error(error) 在主线程执行
    """
    def wrapper():
        try:
            result = target()
            if on_done:
                widget.after(0, lambda: on_done(result))
        except Exception as e:
            if on_error:
                widget.after(0, lambda: on_error(e))

    threading.Thread(target=wrapper, daemon=True).start()


def throttle(interval=0.15):
    """创建节流装饰器/函数，用于进度回调"""
    state = {"last": 0}

    def wrapper(func):
        def throttled(*args, **kwargs):
            now = time.monotonic()
            if now - state["last"] >= interval:
                state["last"] = now
                return func(*args, **kwargs)
        return throttled
    return wrapper
