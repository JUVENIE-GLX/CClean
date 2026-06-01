import customtkinter as ctk
import threading
from core.analyzer import SystemAnalyzer
from gui.widgets import (
    create_card, create_control_card, create_page_title,
    create_action_button, show_confirm_dialog, run_in_thread,
)


class OptimizePanel(ctk.CTkFrame):
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        self.analyzer = SystemAnalyzer()
        self._create_widgets()

    def _create_widgets(self):
        mw = self.main_window

        # 标题
        self.title_label = create_page_title(self, mw, "优化建议")
        self.title_label.pack(pady=(12, 24), anchor="w")

        # 控制区域
        self.control_card, control_inner = create_control_card(self, mw)
        self.control_card.pack(fill="x", pady=(0, 16))

        self.scan_btn = create_action_button(
            control_inner, mw, "检测优化项", "accent", command=self._start_scan,
        )
        self.scan_btn.pack(side="left")

        # 结果区域
        self.result_card = create_card(self, mw)
        self.result_card.pack(fill="both", expand=True)

        self.result_title = ctk.CTkLabel(
            self.result_card, text="检测结果",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.result_title.pack(anchor="w", padx=24, pady=(20, 10))

        self.result_frame = ctk.CTkScrollableFrame(
            self.result_card, fg_color="transparent"
        )
        self.result_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def refresh_theme(self):
        """刷新主题颜色"""
        mw = self.main_window
        self.title_label.configure(text_color=mw.TEXT_COLOR)
        self.control_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.scan_btn.configure(fg_color=mw.ACCENT_COLOR, hover_color=mw.ACCENT_HOVER)
        self.result_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.result_title.configure(text_color=mw.CARD_TITLE)

    def _start_scan(self):
        """开始检测"""
        self.scan_btn.configure(state="disabled")
        threading.Thread(target=self._run_scan, daemon=True).start()

    def _run_scan(self):
        """执行检测"""
        results = self.analyzer.analyze()
        self.after(0, lambda: self._show_results(results))

    def _show_results(self, results):
        """显示结果"""
        # 清空旧结果
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        for item in results:
            self._create_card(item)

        self.scan_btn.configure(state="normal")
        self.main_window.update_status(f"检测完成，发现 {len(results)} 个优化项")

    def _create_card(self, item):
        """创建优化项卡片"""
        mw = self.main_window

        # 风险颜色
        risk_colors = {
            "低风险": mw.SUCCESS_COLOR,
            "中风险": mw.WARNING_COLOR,
            "高风险": mw.DANGER_COLOR,
        }
        risk_color = risk_colors.get(item["risk"], "gray")

        # 风险背景色 — 从主题读取
        risk_bg_map = {
            "低风险": getattr(mw, 'RISK_BG_LOW', "#2a3a2a"),
            "中风险": getattr(mw, 'RISK_BG_MED', "#3a3520"),
            "高风险": getattr(mw, 'RISK_BG_HIGH', "#3a2020"),
        }
        risk_bg_color = risk_bg_map.get(item["risk"], "#2a2a2a")

        card = ctk.CTkFrame(
            self.result_frame,
            fg_color=mw.ITEM_BG,
            border_color=mw.BORDER_COLOR,
            border_width=1,
            corner_radius=10,
        )
        card.pack(fill="x", pady=6)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        # 左侧信息
        info_frame = ctk.CTkFrame(inner, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True)

        name_label = ctk.CTkLabel(
            info_frame, text=item["name"],
            font=("Microsoft YaHei UI", 14, "bold"), text_color=mw.TEXT_COLOR
        )
        name_label.pack(anchor="w")

        desc_label = ctk.CTkLabel(
            info_frame, text=item["desc"],
            font=("Microsoft YaHei UI", 11), text_color=mw.LABEL_TEXT
        )
        desc_label.pack(anchor="w", pady=(4, 0))

        # 风险标签和可释放空间
        bottom_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        bottom_frame.pack(anchor="w", pady=(8, 0))

        risk_label = ctk.CTkLabel(
            bottom_frame,
            text=item["risk"],
            font=("Microsoft YaHei UI", 10),
            text_color=risk_color,
            fg_color=risk_bg_color,
            corner_radius=16,
            width=70,
            height=24,
        )
        risk_label.pack(side="left")

        if item.get("space"):
            space_label = ctk.CTkLabel(
                bottom_frame,
                text=f"可释放: {item['space']}",
                font=("Consolas", 12),
                text_color=mw.ACCENT_COLOR,
            )
            space_label.pack(side="left", padx=12)

        # 右侧操作按钮
        if item.get("action"):
            btn = ctk.CTkButton(
                inner,
                text=item.get("action_text", "执行"),
                font=("Microsoft YaHei UI", 12),
                fg_color=risk_color if item["risk"] != "低风险" else mw.SUCCESS_COLOR,
                hover_color=mw.ACCENT_HOVER,
                text_color="#000000" if item["risk"] == "低风险" else "#ffffff",
                height=32,
                corner_radius=8,
                command=lambda: self._execute_action(item),
            )
            btn.pack(side="right")

    def _execute_action(self, item):
        """执行优化操作"""
        mw = self.main_window

        show_confirm_dialog(
            self, mw,
            title="确认操作",
            message=f"确定要执行 {item['name']} 吗？\n{item['desc']}",
            confirm_text="确认执行",
            confirm_color_type="warning",
            on_confirm=lambda: self._run_action(item),
        )

    def _run_action(self, item):
        """执行操作"""
        def do_action():
            return self.analyzer.execute(item)

        run_in_thread(self, do_action, on_done=lambda r: self._action_complete(item, r))

    def _action_complete(self, item, result):
        """操作完成"""
        if result["success"]:
            self.main_window.update_status(f"{item['name']} 执行成功")
        else:
            self.main_window.update_status(f"{item['name']} 执行失败: {result.get('error', '')}")
