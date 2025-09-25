import tkinter as tk
from tkinter import ttk, simpledialog

class AddItemDialog:
    def __init__(self, parent):
        self.parent = parent
        self.top = tk.Toplevel(parent)
        self.top.title("添加项目")
        self.top.geometry("450x350")
        self.top.resizable(False, False)
        
        # 使对话框成为模态窗口
        self.top.transient(parent)
        self.top.grab_set()
        
        # 居中显示
        self.top.update_idletasks()
        width = self.top.winfo_width()
        height = self.top.winfo_height()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (width // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (height // 2)
        self.top.geometry(f"{width}x{height}+{x}+{y}")
        
        # 初始化结果变量
        self.result = False
        self.content = ""
        self.completed = False
        self.priority = "中"
        self.due_date = ""
        self.category = "未分类"
        
        # 创建主框架
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 项目内容
        content_label = tk.Label(main_frame, text="项目内容:")
        content_label.pack(anchor="w", pady=(0, 5))
        
        self.content_text = tk.Text(main_frame, height=8)
        self.content_text.pack(fill=tk.X, pady=(0, 10))
        
        # 创建选项框架
        options_frame = tk.Frame(main_frame)
        options_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 完成状态
        status_frame = tk.Frame(options_frame)
        status_frame.pack(fill=tk.X, pady=(0, 5))
        
        status_label = tk.Label(status_frame, text="完成状态:", width=10)
        status_label.pack(side=tk.LEFT)
        
        self.status_var = tk.StringVar(value="未完成")
        status_combobox = ttk.Combobox(status_frame, textvariable=self.status_var, values=["未完成", "已完成"], state="readonly", width=10)
        status_combobox.pack(side=tk.LEFT, padx=(0, 20))
        
        # 优先级
        priority_frame = tk.Frame(options_frame)
        priority_frame.pack(fill=tk.X, pady=(0, 5))
        
        priority_label = tk.Label(priority_frame, text="优先级:", width=10)
        priority_label.pack(side=tk.LEFT)
        
        self.priority_var = tk.StringVar(value="中")
        priority_combobox = ttk.Combobox(priority_frame, textvariable=self.priority_var, values=["低", "中", "高"], state="readonly", width=10)
        priority_combobox.pack(side=tk.LEFT, padx=(0, 20))
        
        # 截止日期
        date_frame = tk.Frame(options_frame)
        date_frame.pack(fill=tk.X, pady=(0, 5))
        
        date_label = tk.Label(date_frame, text="截止日期:", width=10)
        date_label.pack(side=tk.LEFT)
        
        # 简化的日期输入，使用文本框
        self.date_var = tk.StringVar()
        date_entry = tk.Entry(date_frame, textvariable=self.date_var, width=15)
        date_entry.pack(side=tk.LEFT, padx=(0, 20))
        date_hint = tk.Label(date_frame, text="(格式: YYYY-MM-DD)", fg="gray")
        date_hint.pack(side=tk.LEFT)
        
        # 分类
        category_frame = tk.Frame(options_frame)
        category_frame.pack(fill=tk.X, pady=(0, 5))
        
        category_label = tk.Label(category_frame, text="分类:", width=10)
        category_label.pack(side=tk.LEFT)
        
        self.category_var = tk.StringVar(value="未分类")
        category_entry = tk.Entry(category_frame, textvariable=self.category_var, width=20)
        category_entry.pack(side=tk.LEFT)
        
        # 按钮区域
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(10, 0))
        
        # 右侧对齐的空白框架
        right_space = tk.Frame(button_frame)
        right_space.pack(side=tk.RIGHT)
        
        cancel_btn = tk.Button(button_frame, text="取消", width=10, command=self.on_cancel)
        cancel_btn.pack(side=tk.RIGHT, padx=(0, 10))
        
        ok_btn = tk.Button(button_frame, text="确定", width=10, command=self.on_ok)
        ok_btn.pack(side=tk.RIGHT)
        
        # 绑定回车键和ESC键
        self.top.bind("<Return>", lambda event: self.on_ok())
        self.top.bind("<Escape>", lambda event: self.on_cancel())
        
    def on_ok(self):
        """确定按钮回调"""
        content = self.content_text.get("1.0", tk.END).strip()
        if not content:
            # 显示错误信息
            error_label = tk.Label(self.top, text="项目内容不能为空！", fg="red")
            error_label.pack(side=tk.BOTTOM, pady=(5, 0))
            # 3秒后移除错误信息
            self.top.after(3000, error_label.destroy)
            return
        
        self.result = True
        self.content = content
        self.completed = (self.status_var.get() == "已完成")
        self.priority = self.priority_var.get()
        self.due_date = self.date_var.get().strip()
        self.category = self.category_var.get().strip() or "未分类"
        
        self.top.destroy()
        
    def on_cancel(self):
        """取消按钮回调"""
        self.result = False
        self.top.destroy()