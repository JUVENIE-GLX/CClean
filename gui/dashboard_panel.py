# -*- coding: utf-8 -*-
import customtkinter as ctk
import psutil
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DashboardPanel(ctk.CTkFrame):
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        self._create_widgets()

    def _create_widgets(self):
        mw = self.main_window

        # Page title
        self.title_label = ctk.CTkLabel(
            self, text="系统概览",
            font=("Microsoft YaHei UI", 22, "bold"),
            text_color=mw.TEXT_COLOR
        )
        self.title_label.pack(pady=(8, 20), anchor="w")

        # === Stats Card (single card containing 3 stats) ===
        self.stats_card = ctk.CTkFrame(
            self, fg_color=mw.CARD_COLOR,
            border_color=mw.BORDER_COLOR, border_width=1, corner_radius=16
        )
        self.stats_card.pack(fill="x", pady=(0, 16))

        stats_inner = ctk.CTkFrame(self.stats_card, fg_color="transparent")
        stats_inner.pack(fill="x", padx=24, pady=22)

        self.stat_cards = []
        stat_data = [
            ("总容量", "-- GB", "NVMe SSD", mw.ACCENT_COLOR),
            ("已使用", "-- GB", "占总量 --%", "#ffb74d"),
            ("可用空间", "-- GB", "空间不足时提醒", "#a5d6a7"),
        ]

        for i, (label, value, sub, color) in enumerate(stat_data):
            sc = self._create_stat_item(stats_inner, label, value, sub, color)
            if i < 2:
                sc.pack(side="left", fill="x", expand=True, padx=(0, 16))
            else:
                sc.pack(side="left", fill="x", expand=True)
            self.stat_cards.append(sc)

        # === Chart Row (progress + pie side by side) ===
        chart_row = ctk.CTkFrame(self, fg_color="transparent")
        chart_row.pack(fill="x", pady=(0, 16))
        chart_row.grid_columnconfigure(0, weight=1)
        chart_row.grid_columnconfigure(1, weight=1)

        # Progress card
        self.progress_card = ctk.CTkFrame(
            chart_row, fg_color=mw.CARD_COLOR,
            border_color=mw.BORDER_COLOR, border_width=1, corner_radius=16
        )
        self.progress_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        pc_inner = ctk.CTkFrame(self.progress_card, fg_color="transparent")
        pc_inner.pack(fill="both", expand=True, padx=24, pady=22)

        self.progress_title = ctk.CTkLabel(
            pc_inner, text="磁盘使用情况",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.progress_title.pack(anchor="w", pady=(0, 14))

        self.progress_bar = ctk.CTkProgressBar(
            pc_inner, height=12, corner_radius=6,
            progress_color=mw.ACCENT_COLOR, fg_color=mw.ITEM_BG
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            pc_inner, text="已使用 -- (-- %)  |  剩余 --",
            font=("Microsoft YaHei UI", 11), text_color=mw.LABEL_TEXT,
            anchor="w"
        )
        self.progress_label.pack(anchor="w", pady=(10, 0))

        # Pie chart card
        self.pie_card = ctk.CTkFrame(
            chart_row, fg_color=mw.CARD_COLOR,
            border_color=mw.BORDER_COLOR, border_width=1, corner_radius=16
        )
        self.pie_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        pie_inner = ctk.CTkFrame(self.pie_card, fg_color="transparent")
        pie_inner.pack(fill="both", expand=True, padx=24, pady=22)

        self.pie_title = ctk.CTkLabel(
            pie_inner, text="空间分布",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        self.pie_title.pack(anchor="w", pady=(0, 10))

        # Pie chart + legend in a horizontal layout
        pie_row = ctk.CTkFrame(pie_inner, fg_color="transparent")
        pie_row.pack(fill="both", expand=True)

        self.chart_container = ctk.CTkFrame(pie_row, fg_color="transparent", width=160, height=160)
        self.chart_container.pack(side="left")
        self.chart_container.pack_propagate(False)

        self.pie_figure = Figure(figsize=(3, 3), dpi=100, facecolor=mw.CHART_BG)
        self._ax = self.pie_figure.add_subplot(111)
        self.pie_canvas = FigureCanvasTkAgg(self.pie_figure, self.chart_container)
        self.pie_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Legend
        legend_frame = ctk.CTkFrame(pie_row, fg_color="transparent")
        legend_frame.pack(side="left", fill="both", expand=True, padx=(20, 0))

        self.legend_items = []
        legend_data = [
            (mw.ACCENT_COLOR, "已使用", "--"),
            (mw.ITEM_BG, "可用空间", "--"),
        ]
        for color, label, val in legend_data:
            row = ctk.CTkFrame(legend_frame, fg_color="transparent")
            row.pack(fill="x", pady=6)

            dot = ctk.CTkLabel(row, text="■", font=("Arial", 10), text_color=color, width=20)
            dot.pack(side="left")

            lbl = ctk.CTkLabel(row, text=label, font=("Microsoft YaHei UI", 11),
                               text_color=mw.LABEL_TEXT)
            lbl.pack(side="left")

            val_lbl = ctk.CTkLabel(row, text=val, font=("Consolas", 11, "bold"),
                                    text_color=color, anchor="e")
            val_lbl.pack(side="right")

            self.legend_items.append((dot, lbl, val_lbl))

        # === Quick Actions Card ===
        self.actions_card = ctk.CTkFrame(
            self, fg_color=mw.CARD_COLOR,
            border_color=mw.BORDER_COLOR, border_width=1, corner_radius=16
        )
        self.actions_card.pack(fill="x")

        act_inner = ctk.CTkFrame(self.actions_card, fg_color="transparent")
        act_inner.pack(fill="x", padx=24, pady=18)

        act_title = ctk.CTkLabel(
            act_inner, text="快捷操作",
            font=("Microsoft YaHei UI", 12), text_color=mw.CARD_TITLE
        )
        act_title.pack(anchor="w", pady=(0, 12))

        btn_row = ctk.CTkFrame(act_inner, fg_color="transparent")
        btn_row.pack(fill="x")

        actions = [
            ("智能扫描", mw.ACCENT_COLOR, "#1a1210", True, "scan"),
            ("清理垃圾", mw.ITEM_BG, mw.TEXT_COLOR, False, "scan"),
            ("查找大文件", mw.ITEM_BG, mw.TEXT_COLOR, False, "bigfile"),
            ("系统优化", mw.ITEM_BG, mw.TEXT_COLOR, False, "optimize"),
        ]

        self.action_buttons = []
        for text, fg, tc, is_primary, panel in actions:
            btn = ctk.CTkButton(
                btn_row, text=text,
                font=("Microsoft YaHei UI", 12, "bold" if is_primary else "normal"),
                fg_color=fg, hover_color=mw.ACCENT_HOVER if is_primary else mw.BORDER_COLOR,
                text_color=tc, height=38, corner_radius=10,
                command=lambda p=panel: mw.show_panel(p),
            )
            btn.pack(side="left", padx=(0, 10))
            self.action_buttons.append(btn)

        # Bind pie chart resize
        self.chart_container.bind("<Configure>", self._on_chart_resize)

        # Load data
        self._refresh_data()

    def _create_stat_item(self, parent, label, value, sub, color):
        """Create a single stat item inside the shared card"""
        mw = self.main_window
        frame = ctk.CTkFrame(parent, fg_color="transparent")

        lbl = ctk.CTkLabel(
            frame, text=label,
            font=("Microsoft YaHei UI", 11), text_color=mw.CARD_TITLE
        )
        lbl.pack(anchor="w", pady=(0, 6))

        val = ctk.CTkLabel(
            frame, text=value,
            font=("Consolas", 28, "bold"), text_color=color
        )
        val.pack(anchor="w", pady=(0, 4))

        sub_lbl = ctk.CTkLabel(
            frame, text=sub,
            font=("Microsoft YaHei UI", 10), text_color=mw.TEXT_DIM
        )
        sub_lbl.pack(anchor="w")

        frame.value_label = val
        frame.label_widget = lbl
        frame.sub_label = sub_lbl
        frame.accent_color = color
        return frame

    def _on_chart_resize(self, event):
        if hasattr(self, '_resize_after_id'):
            self.after_cancel(self._resize_after_id)
        self._resize_after_id = self.after(100, lambda: self._do_chart_resize(event.width, event.height))

    def _do_chart_resize(self, w, h):
        if w > 10 and h > 10:
            dpi = self.pie_figure.get_dpi()
            self.pie_figure.set_size_inches(w / dpi, h / dpi)
            self.pie_canvas.draw_idle()  # 非强制同步渲染

    def pack(self, **kwargs):
        super().pack(**kwargs)
        self.after(50, self._resize_chart_to_fit)

    def _resize_chart_to_fit(self):
        self.chart_container.update_idletasks()
        self._do_chart_resize(
            self.chart_container.winfo_width(),
            self.chart_container.winfo_height(),
        )

    def refresh_theme(self):
        mw = self.main_window
        self.title_label.configure(text_color=mw.TEXT_COLOR)
        self.stats_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)

        for sc in self.stat_cards:
            sc.label_widget.configure(text_color=mw.CARD_TITLE)
            sc.sub_label.configure(text_color=mw.TEXT_DIM)

        self.progress_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.progress_title.configure(text_color=mw.CARD_TITLE)
        self.progress_bar.configure(progress_color=mw.ACCENT_COLOR, fg_color=mw.ITEM_BG)
        self.progress_label.configure(text_color=mw.LABEL_TEXT)

        self.pie_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        self.pie_title.configure(text_color=mw.CARD_TITLE)
        self.pie_figure.set_facecolor(mw.CHART_BG)

        legend_colors = [mw.ACCENT_COLOR, mw.ITEM_BG]
        for i, (dot, lbl, val_lbl) in enumerate(self.legend_items):
            if i < len(legend_colors):
                dot.configure(text_color=legend_colors[i])
                val_lbl.configure(text_color=legend_colors[i])
            lbl.configure(text_color=mw.LABEL_TEXT)

        self.actions_card.configure(fg_color=mw.CARD_COLOR, border_color=mw.BORDER_COLOR)
        for i, btn in enumerate(self.action_buttons):
            if i == 0:
                btn.configure(fg_color=mw.ACCENT_COLOR, hover_color=mw.ACCENT_HOVER, text_color="#000000")
            else:
                btn.configure(fg_color=mw.ITEM_BG, hover_color=mw.ACCENT_HOVER, text_color=mw.TEXT_COLOR)

    def _refresh_data(self):
        from gui.widgets import run_in_thread

        def load():
            usage = psutil.disk_usage("C:\\")
            return (
                usage.total / (1024 ** 3),
                usage.used / (1024 ** 3),
                usage.free / (1024 ** 3),
                usage.percent,
            )

        def on_done(data):
            self._update_display(*data)

        def on_error(e):
            self.main_window.update_status(f"Error: {e}")

        run_in_thread(self, load, on_done=on_done, on_error=on_error)

    def _update_display(self, total_gb, used_gb, free_gb, percent):
        self.stat_cards[0].value_label.configure(text=f"{total_gb:.1f} GB")
        self.stat_cards[1].value_label.configure(text=f"{used_gb:.1f} GB")
        self.stat_cards[2].value_label.configure(text=f"{free_gb:.1f} GB")
        self.stat_cards[1].sub_label.configure(text=f"占总量 {percent:.1f}%")
        self.stat_cards[2].sub_label.configure(
            text="空间不足" if free_gb < 20 else "空间充足"
        )

        self.progress_bar.set(percent / 100)
        self.progress_label.configure(
            text=f"已使用 {used_gb:.1f} GB ({percent:.1f}%)  |  剩余 {free_gb:.1f} GB"
        )

        # Update legend values
        self.legend_items[0][2].configure(text=f"{used_gb:.1f} GB")
        self.legend_items[1][2].configure(text=f"{free_gb:.1f} GB")

        mw = self.main_window
        self._ax.clear()

        sizes = [used_gb, free_gb]
        colors = [mw.ACCENT_COLOR, mw.ITEM_BG]
        wedges, texts, autotexts = self._ax.pie(
            sizes, colors=colors,
            autopct=lambda p: f"{p:.1f}%",
            startangle=90,
            wedgeprops={"linewidth": 0, "edgecolor": mw.CHART_BG},
            textprops={"fontsize": 10},
        )
        for at in autotexts:
            at.set_fontsize(10)
            at.set_color(mw.LEGEND_TEXT)
        self._ax.set_facecolor(mw.CHART_BG)
        self.pie_figure.patch.set_facecolor(mw.CHART_BG)
        self.pie_canvas.draw_idle()

        self.main_window.update_status("数据已刷新")
