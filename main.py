import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from dolist.core.checklist_manager import ChecklistManager
from dolist.ui.main_window import MainWindow
from dolist.utils.file_handler import FileHandler
from dolist.utils.config_manager import ConfigManager

class ChecklistApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dolist_1.0")
        self.root.geometry("800x500")  # 调整窗口大小为更紧凑的尺寸
        
        # 设置窗口图标为32像素大小的图标
        try:
            icon_path = os.path.join("ICON", "LOGO32x32.ico")
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"设置图标失败: {e}")
        
        # 初始化核心组件
        self.checklist_manager = ChecklistManager()
        self.file_handler = FileHandler(self.checklist_manager)
        self.config_manager = ConfigManager()
        
        # 初始化UI
        self.main_window = MainWindow(
            root, 
            self.checklist_manager, 
            self.file_handler, 
            self.config_manager
        )
        
        # 加载默认数据
        self.checklist_manager.load_default_data()
        self.main_window.populate_table()
        self.main_window.update_statistics()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
    def on_close(self):
        """窗口关闭时的处理"""
        if self.checklist_manager.is_modified:
            reply = messagebox.askyesnocancel("提示", "当前清单有未保存的修改，是否保存？")
            if reply is None:  # Cancel
                return
            elif reply:  # Yes
                if not self.file_handler.save():  # 如果保存失败
                    return
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChecklistApp(root)
    root.mainloop()