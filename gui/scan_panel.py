import customtkinter as ctk
import time
import threading
from core.scanner import Scanner
from core.cleaner import Cleaner
from utils.formatter import format_size
from gui.widgets import (
    create_card, create_control_card, create_page_title,
    create_action_button, create_progress_section,
    create_result_item, show_confirm_dialog, run_in_thread,
)


class ScanPanel(ctk.CTkFrame):
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        self.scanner = Scanner()
        self.cleaner = Cleaner()
        self.scan_results = []
        self._create_widgets()

    def _create_widgets(self):
        mw = self.main_window

        # 标题
        self.title_label = create_page_title(self, mw, "智能扫描")
        self.title_label.pack(pady=(12, 24), anchor="w")

        # 控制区域卡片
        self.control_card, control_inner = create_control_card(self, mw)
        self.control_card.pack(fill="x", pady=(0, 16))

        # 扫描按钮
        self.scan_btn = create_action_button(
            control_inner, mw, "开始扫描", "accent", command=self._start_scan,
        )
        self.scan_btn.pack(side="left")

        # 清理按钮
        self.clean_btn = create_action_button(
            control_inner, mw, "清理选中", "danger", command=self._start_clean, state="disabled",
        )
        self.clean_btn.pack(side="left", padx=12)

        # 全选
        self.select_all_var = ctk.BooleanVar(value=True)
        self.select_all = ctk.CTkCheckBox(
            control_inner,
            text="全选",
            font=("Microsoft YaHei UI", 12),
            text_color=mw.TEXT_COLOR,
            fg_color=mw.ACCENT_COLOR,
            variable=self.select_all_var,
            command=self._toggle_select_all,
        )
        self.select_all.pack(side="right")

        self.total_size_label = ctk.CTkLabel(
            control_inner, text="总计: 0",
            font=("Consolas", 13), text_color=mw.ACCENT_COLOR
        )
        self.total_size_label.pack(side="right", padx=16)

        # 进度条
        self.progress_card, self.progress_bar, self.progress_label = create_progress_section(
            self, mw, '点击"开始扫描"以检测垃圾文件',
        )
        self.progress_card.pack(fill="x", pady=(0, 16))

        # 结果列表
        self.result_card = create_card(self, mw)
        self.result_card.pack(fill="both", expand=True)

        self.result_title = ctk.CTkLabel(
            self.result_card, text="扫描结果",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.result_title.pack(anchor="w", padx=24, pady=(20, 10))

        self.result_frame = ctk.CTkScrollableFrame(
            self.result_card, fg_color="transparent"
        )
        self.result_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # 复选框列表
        self.checkboxes = []

    def refresh_theme(self):
        """刷新主题颜色"""
        mw = self.main_window
        self.title_label.configure(text_color=mw.TEXT_COLOR)
        self.control_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.scan_btn.configure(fg_color=mw.ACCENT_COLOR, hover_color=mw.ACCENT_HOVER)
        self.clean_btn.configure(fg_color=mw.DANGER_COLOR, hover_color=mw.DANGER_HOVER)
        self.select_all.configure(text_color=mw.TEXT_COLOR, fg_color=mw.ACCENT_COLOR)
        self.total_size_label.configure(text_color=mw.ACCENT_COLOR)
        self.progress_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.progress_bar.configure(progress_color=mw.ACCENT_COLOR, fg_color=mw.ITEM_BG)
        self.progress_label.configure(text_color=mw.TEXT_DIM)
        self.result_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.result_title.configure(text_color=mw.CARD_TITLE)

    def _start_scan(self):
        """开始扫描"""
        self.scan_btn.configure(state="disabled")
        self.clean_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_label.configure(text="正在扫描...")

        # 清空旧结果
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()

        threading.Thread(target=self._run_scan, daemon=True).start()

    def _run_scan(self):
        """执行扫描"""
        last_update = [0]

        def update_progress(current, total, path):
            now = time.monotonic()
            if now - last_update[0] < 0.15:
                return
            last_update[0] = now
            progress = current / total if total > 0 else 0
            self.after(0, lambda v=progress, t=path: (
                self.progress_bar.set(v),
                self.progress_label.configure(text=f"扫描: {t}"),
            ))

        results = self.scanner.scan(progress_callback=update_progress)
        self.after(0, lambda: self._show_results(results))

    def _show_results(self, results):
        """显示扫描结果"""
        mw = self.main_window
        self.scan_results = results
        total_size = sum(r["size"] for r in results)

        for result in results:
            var = ctk.BooleanVar(value=True)
            _, cb = create_result_item(
                self.result_frame, mw,
                name=result["category"],
                path=result["path"],
                size_text=format_size(result["size"]),
                cb_var=var,
            )
            cb.result_data = result
            cb.var = var
            cb.configure(command=self._update_total)
            self.checkboxes.append(cb)

        self.total_size_label.configure(text=f"总计: {format_size(total_size)}")
        self.progress_label.configure(text=f"扫描完成，发现 {len(results)} 项")
        self.scan_btn.configure(state="normal")
        self.clean_btn.configure(state="normal")
        self.main_window.update_status("扫描完成")

    def _toggle_select_all(self):
        """全选/取消全选"""
        val = self.select_all_var.get()
        for cb in self.checkboxes:
            cb.var.set(val)
        self._update_total()

    def _update_total(self):
        """更新选中项总大小"""
        total = sum(cb.result_data["size"] for cb in self.checkboxes if cb.get())
        self.total_size_label.configure(text=f"总计: {format_size(total)}")

    def _start_clean(self):
        """开始清理"""
        selected = [cb.result_data for cb in self.checkboxes if cb.get()]
        if not selected:
            return

        total_size = sum(r["size"] for r in selected)
        mw = self.main_window

        show_confirm_dialog(
            self, mw,
            title="确认清理",
            message=f"确定要清理选中的 {len(selected)} 项吗？\n将释放 {format_size(total_size)} 空间",
            confirm_text="确认清理",
            confirm_color_type="danger",
            on_confirm=lambda: self._run_clean(selected),
        )

    def _run_clean(self, items):
        """执行清理"""
        self.clean_btn.configure(state="disabled")
        self.scan_btn.configure(state="disabled")
        self.select_all.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_label.configure(text="正在清理...")

        def update_progress(current, total):
            progress = current / total if total > 0 else 0
            self.after(0, lambda: self.progress_bar.set(progress))

        def do_clean():
            return self.cleaner.clean(items, progress_callback=update_progress)

        run_in_thread(self, do_clean, on_done=self._clean_complete)

    def _clean_complete(self, result):
        """清理完成"""
        self.progress_label.configure(
            text=f"清理完成，释放 {format_size(result['freed'])} 空间"
        )
        self.main_window.update_status("清理完成", refresh_disk=True)

        # 清空结果
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()
        self.scan_results = []

        # 重置全选和总计
        self.select_all_var.set(False)
        self.total_size_label.configure(text="总计: 0")
        self.clean_btn.configure(state="disabled")
        self.scan_btn.configure(state="normal")
        self.select_all.configure(state="normal")
