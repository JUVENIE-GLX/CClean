import customtkinter as ctk
import psutil
from themes import THEMES
from gui.scan_panel import ScanPanel
from gui.file_panel import FilePanel
from gui.dashboard_panel import DashboardPanel
from gui.optimize_panel import OptimizePanel
from gui.log_panel import LogPanel

NAV_ICONS = {
    "dashboard": "◉",
    "scan": "◎",
    "bigfile": "◈",
    "optimize": "◇",
    "log": "◫",
}


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("CCLEAN")
        self.geometry("1150x720")
        self.minsize(960, 640)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._theme_key = "warm_sunset"
        self._current_panel = "dashboard"

        self._create_sidebar()
        self._create_content_area()

        self.panels = {}
        self._apply_theme()
        self._init_panels()
        self.show_panel("dashboard")

    def _create_sidebar(self):
        """创建左侧导航栏"""
        self.sidebar = ctk.CTkFrame(
            self, width=210, fg_color="#221814", corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", pady=(28, 32))

        self._logo_label = ctk.CTkLabel(
            logo_frame, text="CCLEAN",
            font=("Consolas", 22, "bold"), text_color="#ff8a65"
        )
        self._logo_label.pack()

        self._version_label = ctk.CTkLabel(
            logo_frame, text="v1.0.0",
            font=("Consolas", 9), text_color="#8d6e63"
        )
        self._version_label.pack(pady=(2, 0))

        # 分隔线
        self._sep = ctk.CTkFrame(self.sidebar, height=1, fg_color="#3d2a1e")
        self._sep.pack(fill="x", padx=18, pady=(0, 16))

        # 导航按钮
        nav_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_container.pack(fill="x", padx=10)

        self.nav_buttons = {}
        self.nav_indicators = {}
        nav_items = [
            ("dashboard", "仪表盘"),
            ("scan", "智能扫描"),
            ("bigfile", "大文件"),
            ("optimize", "优化建议"),
            ("log", "操作日志"),
        ]

        for key, text in nav_items:
            btn_wrapper = ctk.CTkFrame(nav_container, fg_color="transparent", height=40)
            btn_wrapper.pack(fill="x", pady=2)
            btn_wrapper.pack_propagate(False)

            indicator = ctk.CTkFrame(btn_wrapper, width=3, fg_color="transparent", corner_radius=2)
            indicator.pack(side="left", fill="y", padx=(0, 2))
            self.nav_indicators[key] = indicator

            icon = NAV_ICONS.get(key, "•")
            btn = ctk.CTkButton(
                btn_wrapper,
                text=f"  {icon}  {text}",
                font=("Microsoft YaHei UI", 13),
                fg_color="transparent",
                text_color="#e8d5c4",
                hover_color="#ff8a65",
                anchor="w",
                height=38,
                corner_radius=8,
                command=lambda k=key: self.show_panel(k),
            )
            btn.pack(fill="both", expand=True)
            self.nav_buttons[key] = btn

        # 底部区域（状态信息 + 主题切换）
        bottom_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", padx=16, pady=(0, 16))

        # 状态信息
        self.status_label = ctk.CTkLabel(
            bottom_frame, text="就绪",
            font=("Microsoft YaHei UI", 11), text_color="#8d6e63", anchor="w"
        )
        self.status_label.pack(fill="x", pady=(0, 2))

        self.disk_label = ctk.CTkLabel(
            bottom_frame, text="",
            font=("Consolas", 11), text_color="#ff8a65", anchor="w"
        )
        self.disk_label.pack(fill="x", pady=(0, 8))

        # 分隔线
        self.bottom_sep = ctk.CTkFrame(bottom_frame, height=1, fg_color="#3d2a1e")
        self.bottom_sep.pack(fill="x", pady=(0, 8))

        # 主题切换按钮
        self.theme_btn = ctk.CTkButton(
            bottom_frame,
            text="  ◑  极简白净",
            font=("Microsoft YaHei UI", 12),
            fg_color="transparent",
            text_color="#8d6e63",
            hover_color="#3d2a1e",
            anchor="w",
            height=36,
            corner_radius=8,
            command=self._toggle_theme,
        )
        self.theme_btn.pack(fill="x")

        self._update_disk_info()

    def _create_content_area(self):
        """创建右侧内容区域（直接填满剩余空间，无状态栏）"""
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(side="right", fill="both", expand=True, padx=24, pady=20)

    def _update_disk_info(self):
        try:
            usage = psutil.disk_usage("C:\\")
            free_gb = usage.free / (1024 ** 3)
            self.disk_label.configure(text=f"C盘剩余: {free_gb:.1f} GB")
        except Exception:
            self.disk_label.configure(text="C盘剩余: --")

    def _init_panels(self):
        self.panels["dashboard"] = DashboardPanel(self.content_frame, self)
        self.panels["scan"] = ScanPanel(self.content_frame, self)
        self.panels["bigfile"] = FilePanel(self.content_frame, self)
        self.panels["optimize"] = OptimizePanel(self.content_frame, self)
        self.panels["log"] = LogPanel(self.content_frame, self)

    def show_panel(self, name: str):
        self._current_panel = name
        for panel in self.panels.values():
            panel.pack_forget()

        for key, btn in self.nav_buttons.items():
            indicator = self.nav_indicators[key]
            if key == name:
                btn.configure(fg_color=self.ACCENT_COLOR, text_color="#000000")
                indicator.configure(fg_color=self.ACCENT_COLOR)
            else:
                btn.configure(fg_color="transparent", text_color=self.TEXT_COLOR)
                indicator.configure(fg_color="transparent")

        self.panels[name].pack(fill="both", expand=True)

        # 延迟加载日志面板
        if name == "log" and hasattr(self.panels["log"], "ensure_loaded"):
            self.panels["log"].ensure_loaded()

    def update_status(self, text: str, refresh_disk: bool = False):
        self.status_label.configure(text=text)
        if refresh_disk:
            self._update_disk_info()

    def _toggle_theme(self):
        self._theme_key = "minimal_white" if self._theme_key == "warm_sunset" else "warm_sunset"
        self._apply_theme()

    def _apply_theme(self):
        t = THEMES[self._theme_key]
        for key in t:
            if key == "name":
                continue
            setattr(self, key, t[key])

        ctk.set_appearance_mode("light" if self._theme_key == "minimal_white" else "dark")

        self.configure(fg_color=self.BG_COLOR)
        self.sidebar.configure(fg_color=self.SIDEBAR_COLOR)
        self._logo_label.configure(text_color=self.ACCENT_COLOR)
        self._version_label.configure(text_color=self.TEXT_DIM)
        self._sep.configure(fg_color=self.BORDER_COLOR)

        for key, btn in self.nav_buttons.items():
            indicator = self.nav_indicators[key]
            if key == self._current_panel:
                btn.configure(fg_color=self.ACCENT_COLOR, text_color="#000000",
                              hover_color=self.ACCENT_COLOR)
                indicator.configure(fg_color=self.ACCENT_COLOR)
            else:
                btn.configure(fg_color="transparent", text_color=self.TEXT_COLOR,
                              hover_color=self.ACCENT_COLOR)
                indicator.configure(fg_color="transparent")

        next_name = "暮光暖橙" if self._theme_key == "minimal_white" else "极简白净"
        self.theme_btn.configure(text=f"  ◑  {next_name}", text_color=self.TEXT_DIM,
                                  hover_color=self.BORDER_COLOR)
        self.status_label.configure(text_color=self.TEXT_DIM)
        self.disk_label.configure(text_color=self.ACCENT_COLOR)
        self.bottom_sep.configure(fg_color=self.BORDER_COLOR)

        for panel in self.panels.values():
            if hasattr(panel, "refresh_theme"):
                panel.refresh_theme()
