import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.admin import is_admin, request_admin
from gui.main_window import MainWindow


def main():
    # 检查管理员权限
    if not is_admin():
        request_admin()
        return

    # 启动主窗口
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
