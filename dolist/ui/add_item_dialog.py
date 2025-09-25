import tkinter as tk
from tkinter import ttk, simpledialog
import calendar
from datetime import datetime
import os

class Calendar:
    """日历组件类，用于选择日期"""
    def __init__(self, parent, x=0, y=0, width=0, height=0):
        self.parent = parent
        self.top = tk.Toplevel(parent)
        self.top.title("选择日期")
        self.top.geometry("280x280")  # 增加高度以容纳确认/取消按钮
        self.top.resizable(False, False)
        
        # 设置窗口图标为32像素大小的图标
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', '..', 'ICON', 'LOGO32x32.ico')
            self.top.iconbitmap(icon_path)
        except Exception as e:
            print(f"设置日历图标失败: {e}")
        
        # 使日历成为模态窗口
        self.top.transient(parent)
        # 使用grab_set确保日历窗口获得焦点
        self.top.grab_set()
        
        # 如果提供了位置参数，在单元格附近显示，否则居中显示
        self.top.update_idletasks()
        win_width = self.top.winfo_width()
        win_height = self.top.winfo_height()
        
        if x > 0 and y > 0:
            # 在单元格位置下方显示
            win_x = parent.winfo_rootx() + x
            win_y = parent.winfo_rooty() + y + height
            
            # 确保窗口不会超出屏幕
            screen_width = self.top.winfo_screenwidth()
            screen_height = self.top.winfo_screenheight()
            
            if win_x + win_width > screen_width:
                win_x = screen_width - win_width
            if win_y + win_height > screen_height:
                win_y = parent.winfo_rooty() - win_height
        else:
            # 居中显示
            win_x = parent.winfo_x() + (parent.winfo_width() // 2) - (win_width // 2)
            win_y = parent.winfo_y() + (parent.winfo_height() // 2) - (win_height // 2)
        
        self.top.geometry(f"{win_width}x{win_height}+{win_x}+{win_y}")
        
        # 初始化结果
        self.result = None
        
        # 获取当前日期
        now = datetime.now()
        self.year = now.year
        self.month = now.month
        
        # 创建顶部导航栏
        nav_frame = tk.Frame(self.top)
        nav_frame.pack(fill=tk.X, pady=(5, 10))
        
        # 年份和月份切换按钮
        prev_year_btn = tk.Button(nav_frame, text="<<", width=3, command=self.prev_year)
        prev_year_btn.pack(side=tk.LEFT, padx=5)
        
        prev_month_btn = tk.Button(nav_frame, text="<", width=3, command=self.prev_month)
        prev_month_btn.pack(side=tk.LEFT, padx=2)
        
        # 显示当前年月
        self.year_month_var = tk.StringVar(value=f"{self.year}年 {self.month}月")
        year_month_label = tk.Label(nav_frame, textvariable=self.year_month_var, font=(("SimHei", 10, "bold")))
        year_month_label.pack(side=tk.LEFT, padx=20)
        
        next_month_btn = tk.Button(nav_frame, text=">", width=3, command=self.next_month)
        next_month_btn.pack(side=tk.LEFT, padx=2)
        
        next_year_btn = tk.Button(nav_frame, text=">>", width=3, command=self.next_year)
        next_year_btn.pack(side=tk.LEFT, padx=5)
        
        # 创建星期标签
        days_of_week = ["日", "一", "二", "三", "四", "五", "六"]
        days_frame = tk.Frame(self.top)
        days_frame.pack(fill=tk.X, padx=10)
        
        for day in days_of_week:
            day_label = tk.Label(days_frame, text=day, width=3, fg="blue")
            day_label.pack(side=tk.LEFT, padx=1)
        
        # 创建日期按钮框架
        self.dates_frame = tk.Frame(self.top)
        self.dates_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建按钮区域
        button_frame = tk.Frame(self.top)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)

        # 绑定Escape键到取消操作
        self.top.bind("<Escape>", lambda event: self.cancel_selection())

        # 创建今天按钮
        today_btn = tk.Button(self.top, text="今天", command=self.select_today)
        today_btn.pack(side=tk.BOTTOM, pady=5)
        
        # 渲染日历
        self.render_calendar()
        
        # 添加协议处理程序，确保窗口关闭时正确设置状态
        self.top.protocol("WM_DELETE_WINDOW", self.cancel_selection)
        
        # 窗口状态变量，用于同步
        self.is_closed = False
        
    def render_calendar(self):
        """渲染日历表格"""
        # 清空现有日期按钮
        for widget in self.dates_frame.winfo_children():
            widget.destroy()
        
        # 获取当月第一天是星期几，以及当月的天数
        cal = calendar.monthcalendar(self.year, self.month)
        
        # 获取当前日期
        now = datetime.now()
        current_date = now.day if now.year == self.year and now.month == self.month else None
        
        # 创建日期按钮
        for week in cal:
            week_frame = tk.Frame(self.dates_frame)
            week_frame.pack(fill=tk.X)
            
            for day in week:
                if day == 0:
                    # 空白位置
                    blank_label = tk.Label(week_frame, width=3)
                    blank_label.pack(side=tk.LEFT, padx=1)
                else:
                    # 创建日期按钮
                    btn_text = str(day)
                    btn = tk.Button(week_frame, text=btn_text, width=3, 
                                  command=lambda d=day: self.select_date(d))
                    
                    # 如果是今天，高亮显示
                    if day == current_date:
                        btn.config(bg="yellow")
                    
                    btn.pack(side=tk.LEFT, padx=1)
        
        # 更新年月显示
        self.year_month_var.set(f"{self.year}年 {self.month}月")
        
    def prev_month(self):
        """切换到上个月"""
        self.month -= 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self.render_calendar()
        
    def next_month(self):
        """切换到下个月"""
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        self.render_calendar()
        
    def prev_year(self):
        """切换到上一年"""
        self.year -= 1
        self.render_calendar()
        
    def next_year(self):
        """切换到下一年"""
        self.year += 1
        self.render_calendar()
        
    def select_date(self, day):
        """选择日期"""
        self.selected_date = day
        # 点击日期后自动确认
        self.confirm_selection()
        
    def confirm_selection(self):
        """确认选择"""
        if hasattr(self, 'selected_date') and self.selected_date:
            # 格式化日期为 YYYY-MM-DD
            self.result = f"{self.year:04d}-{self.month:02d}-{self.selected_date:02d}"
        
        # 使用延迟销毁，确保事件循环正确处理
        self.close_window()
        
    def cancel_selection(self):
        """取消选择"""
        self.result = None
        
        # 使用延迟销毁，确保事件循环正确处理
        self.close_window()
        
    def close_window(self):
        """安全关闭窗口"""
        if not self.is_closed and self.top:
            self.is_closed = True
            # 先释放焦点
            self.top.grab_release()
            # 使用after进行延迟销毁，确保上层的wait_window可以正确检测到窗口关闭
            self.top.after(10, self._destroy_window)
            
    def _destroy_window(self):
        """实际执行窗口销毁的内部方法"""
        if self.top:
            try:
                # 强制设置窗口状态为关闭
                self.top.withdraw()
                self.top.destroy()
                self.top = None
            except tk.TclError:
                # 忽略已经被销毁的窗口错误
                pass
        
    def select_today(self):
        """选择今天"""
        now = datetime.now()
        self.selected_date = now.day
        self.result = f"{now.year:04d}-{now.month:02d}-{now.day:02d}"
        
        # 使用延迟销毁，确保事件循环正确处理
        self.close_window()
        
class AddItemDialog:
    def __init__(self, parent):
        self.parent = parent
        self.top = tk.Toplevel(parent)
        self.top.title("添加项目")
        self.top.geometry("450x450")
        self.top.resizable(False, False)
        
        # 设置窗口图标为32像素大小的图标
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', '..', 'ICON', 'LOGO32x32.ico')
            self.top.iconbitmap(icon_path)
        except Exception as e:
            print(f"设置对话框图标失败: {e}")
        
        # 使对话框成为模态窗口
        self.top.transient(parent)
        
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
        
        # 项目内容区域 - 占据顶部大部分空间
        content_label = tk.Label(main_frame, text="项目内容:")
        content_label.pack(anchor="w", pady=(0, 5))
        
        self.content_text = tk.Text(main_frame, height=18)  # 增加高度到红线位置
        self.content_text.pack(fill=tk.X, pady=(0, 10))
        
        # 绑定Tab键插入换行符而不是跳转到下一个控件
        self.content_text.bind("<Tab>", self.insert_newline)
        
        # 创建一个占位框架，用于将选项容器和按钮推到底部
        spacer = tk.Frame(main_frame)
        spacer.pack(fill=tk.Y, expand=True)
        
        # 创建选项容器，带有边框，吸附于窗口下方
        self.options_container = tk.Frame(main_frame, bd=1, relief=tk.GROOVE, padx=10, pady=10)
        self.options_container.pack(fill=tk.X, pady=(0, 10))
        
        # 完成状态
        status_frame = tk.Frame(self.options_container)
        status_frame.pack(fill=tk.X, pady=(0, 5), anchor="w")
        
        status_label = tk.Label(status_frame, text="完成状态:", width=10, anchor="w")
        status_label.pack(side=tk.LEFT)
        
        self.status_var = tk.StringVar(value="未完成")
        status_combobox = ttk.Combobox(status_frame, textvariable=self.status_var, values=["未完成", "已完成"], state="readonly", width=10)
        status_combobox.pack(side=tk.LEFT, padx=(0, 20))
        
        # 优先级
        priority_frame = tk.Frame(self.options_container)
        priority_frame.pack(fill=tk.X, pady=(0, 5), anchor="w")
        
        priority_label = tk.Label(priority_frame, text="优先级:", width=10, anchor="w")
        priority_label.pack(side=tk.LEFT)
        
        self.priority_var = tk.StringVar(value="中")
        priority_combobox = ttk.Combobox(priority_frame, textvariable=self.priority_var, values=["低", "中", "高"], state="readonly", width=10)
        priority_combobox.pack(side=tk.LEFT, padx=(0, 20))
        
        # 截止日期
        date_frame = tk.Frame(self.options_container)
        date_frame.pack(fill=tk.X, pady=(0, 5), anchor="w")
        
        date_label = tk.Label(date_frame, text="截止日期:", width=10, anchor="w")
        date_label.pack(side=tk.LEFT)
        
        # 使用日历选择日期
        self.date_var = tk.StringVar()
        date_entry = tk.Entry(date_frame, textvariable=self.date_var, width=15)
        date_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # 添加日历按钮
        self.calendar_btn = tk.Button(date_frame, text="选择日期", command=self.open_calendar)
        self.calendar_btn.pack(side=tk.LEFT)
        
        # 分类
        category_frame = tk.Frame(self.options_container)
        category_frame.pack(fill=tk.X, pady=(0, 5), anchor="w")
        
        category_label = tk.Label(category_frame, text="分类:", width=10, anchor="w")
        category_label.pack(side=tk.LEFT)
        
        self.category_var = tk.StringVar(value="未分类")
        category_entry = tk.Entry(category_frame, textvariable=self.category_var, width=20)
        category_entry.pack(side=tk.LEFT)
        
        # 创建按钮区域，在最底部，按钮居中对齐
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # 创建一个居中框架
        center_frame = tk.Frame(button_frame)
        center_frame.pack(anchor="center")
        
        # 取消按钮
        cancel_button = tk.Button(center_frame, text="取消", command=self.cancel, width=10)
        cancel_button.pack(side=tk.LEFT, padx=10)
        
        # 确定按钮
        confirm_button = tk.Button(center_frame, text="确定", command=self.confirm, width=10)
        confirm_button.pack(side=tk.LEFT, padx=10)
        
        # 绑定回车键和ESC键
        self.top.bind("<Return>", lambda event: self.confirm())
        self.top.bind("<Escape>", lambda event: self.cancel())
    
    def insert_newline(self, event):
        """在文本框中插入换行符"""
        self.content_text.insert(tk.INSERT, '\n')
        return "break"  # 阻止默认行为
        
    def open_calendar(self):
        """打开日历选择器"""
        # AddItemDialog中的日历应该居中显示，不传入位置参数
        calendar_dialog = Calendar(self.top)
        self.top.wait_window(calendar_dialog.top)
        
        if calendar_dialog.result:
            self.date_var.set(calendar_dialog.result)
            self.due_date = calendar_dialog.result
            
    def confirm(self):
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
        self.due_date = self.date_var.get()
        self.category = self.category_var.get()
        
        self.top.destroy()
        
    def cancel(self):
        """取消按钮回调"""
        self.result = False
        self.top.destroy()
        
    def on_ok(self):
        """确定按钮的别名，用于保持兼容性"""
        self.confirm()
        
    def on_cancel(self):
        """取消按钮的别名，用于保持兼容性"""
        self.cancel()