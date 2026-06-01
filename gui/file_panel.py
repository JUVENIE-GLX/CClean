import customtkinter as ctk
import time
import threading
from tkinter import filedialog
from core.mover import LargeFileMover
from utils.formatter import format_size
from gui.widgets import (
    create_card, create_control_card, create_page_title,
    create_action_button, create_progress_section,
    create_result_item, run_in_thread,
)


class FilePanel(ctk.CTkFrame):
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        self.mover = LargeFileMover()
        self.files = []
        self._create_widgets()

    def _create_widgets(self):
        mw = self.main_window

        # 标题
        self.title_label = create_page_title(self, mw, "大文件管理")
        self.title_label.pack(pady=(12, 24), anchor="w")

        # 控制区域卡片
        self.control_card, control_inner = create_control_card(self, mw)
        self.control_card.pack(fill="x", pady=(0, 16))

        # 阈值设置
        self.threshold_label = ctk.CTkLabel(
            control_inner, text="阈值 (MB):",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.threshold_label.pack(side="left")

        self.threshold_entry = ctk.CTkEntry(
            control_inner, width=80,
            fg_color=mw.INPUT_BG,
            border_color=mw.BORDER_COLOR,
            text_color=mw.TEXT_COLOR,
        )
        self.threshold_entry.pack(side="left", padx=8)
        self.threshold_entry.insert(0, "100")

        # 扫描按钮
        self.scan_btn = create_action_button(
            control_inner, mw, "扫描大文件", "accent", command=self._start_scan,
        )
        self.scan_btn.pack(side="left", padx=8)

        # 转移按钮
        self.move_btn = create_action_button(
            control_inner, mw, "转移选中", "success", command=self._start_move, state="disabled",
        )
        self.move_btn.pack(side="left")

        # 进度条
        self.progress_card, self.progress_bar, self.progress_label = create_progress_section(
            self, mw, '设置阈值后点击"扫描大文件"',
        )
        self.progress_card.pack(fill="x", pady=(0, 16))

        # 结果表格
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

        # 表头
        self.header = ctk.CTkFrame(self.result_frame, fg_color=mw.HEADER_BG, corner_radius=6)
        self.header.pack(fill="x", pady=3)

        ctk.CTkLabel(self.header, text="文件名", font=("Microsoft YaHei UI", 11, "bold"),
                     text_color=mw.CARD_TITLE, width=200).pack(side="left", padx=12, pady=8)
        ctk.CTkLabel(self.header, text="大小", font=("Microsoft YaHei UI", 11, "bold"),
                     text_color=mw.CARD_TITLE, width=80).pack(side="left", padx=12, pady=8)
        ctk.CTkLabel(self.header, text="路径", font=("Microsoft YaHei UI", 11, "bold"),
                     text_color=mw.CARD_TITLE).pack(side="left", padx=12, pady=8, fill="x", expand=True)

        self.items_frame = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        self.items_frame.pack(fill="both", expand=True)

        self.checkboxes = []

    def refresh_theme(self):
        """刷新主题颜色"""
        mw = self.main_window
        self.title_label.configure(text_color=mw.TEXT_COLOR)
        self.control_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.threshold_label.configure(text_color=mw.CARD_TITLE)
        self.threshold_entry.configure(fg_color=mw.INPUT_BG, border_color=mw.BORDER_COLOR, text_color=mw.TEXT_COLOR)
        self.scan_btn.configure(fg_color=mw.ACCENT_COLOR, hover_color=mw.ACCENT_HOVER)
        self.move_btn.configure(fg_color=mw.SUCCESS_COLOR, hover_color=mw.SUCCESS_HOVER)
        self.progress_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.progress_bar.configure(progress_color=mw.ACCENT_COLOR, fg_color=mw.ITEM_BG)
        self.progress_label.configure(text_color=mw.TEXT_DIM)
        self.result_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.result_title.configure(text_color=mw.CARD_TITLE)
        self.header.configure(fg_color=mw.HEADER_BG)

    def _start_scan(self):
        """开始扫描"""
        try:
            threshold_mb = int(self.threshold_entry.get())
        except ValueError:
            self.progress_label.configure(text="请输入有效的阈值")
            return

        self.scan_btn.configure(state="disabled")
        self.move_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_label.configure(text="正在扫描大文件...")

        # 清空旧结果
        for widget in self.items_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()

        threading.Thread(target=self._run_scan, args=(threshold_mb,), daemon=True).start()

    def _run_scan(self, threshold_mb):
        """执行扫描"""
        last_update = [0]

        def update_progress(current, total, path):
            now = time.monotonic()
            if now - last_update[0] < 0.15:
                return
            last_update[0] = now
            progress = current / total if total > 0 else 0
            self.after(0, lambda v=progress: self.progress_bar.set(v))

        files = self.mover.scan_large_files(threshold_mb, progress_callback=update_progress)
        self.after(0, lambda: self._show_results(files))

    def _show_results(self, files):
        """显示结果"""
        mw = self.main_window
        self.files = files
        total_size = sum(f["size"] for f in files)

        for file in files:
            var = ctk.BooleanVar(value=False)
            _, cb = create_result_item(
                self.items_frame, mw,
                name=file["name"],
                path=file["path"],
                size_text=format_size(file["size"]),
                cb_var=var,
            )
            cb.file_data = file
            cb.var = var
            self.checkboxes.append(cb)

        self.progress_label.configure(
            text=f"发现 {len(files)} 个大文件，总计 {format_size(total_size)}"
        )
        self.scan_btn.configure(state="normal")
        if files:
            self.move_btn.configure(state="normal")
        self.main_window.update_status("大文件扫描完成")

    def _start_move(self):
        """开始转移"""
        selected = [cb.file_data for cb in self.checkboxes if cb.get()]
        if not selected:
            return

        target_dir = filedialog.askdirectory(title="选择目标文件夹")
        if not target_dir:
            return

        self.move_btn.configure(state="disabled")
        self.scan_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_label.configure(text="正在转移文件...")

        def update_progress(current, total):
            progress = current / total if total > 0 else 0
            self.after(0, lambda: self.progress_bar.set(progress))

        def do_move():
            result = self.mover.move_files(selected, target_dir, progress_callback=update_progress)
            self.after(0, lambda: self._move_complete(result))

        threading.Thread(target=do_move, daemon=True).start()

    def _move_complete(self, result):
        """转移完成"""
        self.progress_label.configure(
            text=f"转移完成，移动 {result['moved']} 个文件，释放 {format_size(result['freed'])}"
        )
        self.scan_btn.configure(state="normal")
        self.main_window.update_status("文件转移完成", refresh_disk=True)

        # 清空结果列表（文件已转移）
        for widget in self.items_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()
        self.files = []
        self.move_btn.configure(state="disabled")
