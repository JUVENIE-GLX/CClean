import customtkinter as ctk
from tkinter import filedialog
from utils.logger import get_logs, export_logs
from gui.widgets import create_card, create_control_card, create_page_title, create_action_button


class LogPanel(ctk.CTkFrame):
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        self._create_widgets()

    def _create_widgets(self):
        mw = self.main_window

        # 标题
        self.title_label = create_page_title(self, mw, "操作日志")
        self.title_label.pack(pady=(12, 24), anchor="w")

        # 控制区域
        self.control_card, control_inner = create_control_card(self, mw)
        self.control_card.pack(fill="x", pady=(0, 16))

        # 刷新按钮
        self.refresh_btn = create_action_button(
            control_inner, mw, "刷新日志", "accent", command=self._refresh_logs,
        )
        self.refresh_btn.pack(side="left")

        # 导出按钮
        self.export_btn = create_action_button(
            control_inner, mw, "导出日志", "success", command=self._export_logs,
        )
        self.export_btn.pack(side="left", padx=12)

        # 日志内容卡片
        self.log_card = create_card(self, mw)
        self.log_card.pack(fill="both", expand=True)

        self.log_title = ctk.CTkLabel(
            self.log_card, text="日志内容",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.log_title.pack(anchor="w", padx=24, pady=(20, 10))

        self.log_text = ctk.CTkTextbox(
            self.log_card,
            font=("Consolas", 12),
            fg_color=mw.INPUT_BG,
            text_color=mw.TEXT_COLOR,
            border_color=mw.BORDER_COLOR,
            border_width=1,
            corner_radius=8,
        )
        self.log_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 延迟加载 — 避免阻塞启动
        self._loaded = False

    def ensure_loaded(self):
        """首次显示时加载日志"""
        if not self._loaded:
            self._loaded = True
            self._refresh_logs()

    def refresh_theme(self):
        """刷新主题颜色"""
        mw = self.main_window
        self.title_label.configure(text_color=mw.TEXT_COLOR)
        self.control_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.refresh_btn.configure(fg_color=mw.ACCENT_COLOR, hover_color=mw.ACCENT_HOVER)
        self.export_btn.configure(fg_color=mw.SUCCESS_COLOR)
        self.log_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.log_title.configure(text_color=mw.CARD_TITLE)
        self.log_text.configure(fg_color=mw.INPUT_BG, text_color=mw.TEXT_COLOR, border_color=mw.BORDER_COLOR)

    def _refresh_logs(self):
        """刷新日志"""
        logs = get_logs()
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")

        if logs:
            self.log_text.insert("1.0", "".join(logs))
        else:
            self.log_text.insert("1.0", "暂无日志记录")

        self.log_text.configure(state="disabled")
        self.main_window.update_status("日志已刷新")

    def _export_logs(self):
        """导出日志"""
        target = filedialog.asksaveasfilename(
            title="导出日志",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt")],
        )
        if target:
            if export_logs(target):
                self.main_window.update_status(f"日志已导出到: {target}")
            else:
                self.main_window.update_status("导出失败")
