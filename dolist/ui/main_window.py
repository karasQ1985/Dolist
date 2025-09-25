import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as messagebox
import tkinter.simpledialog as simpledialog
from tkinter import Frame, Button, font
import os
from dolist.ui.add_item_dialog import AddItemDialog, Calendar
from datetime import datetime

class MainWindow:
    def __init__(self, root, checklist_manager, file_handler, config_manager):
        self.root = root
        self.checklist_manager = checklist_manager
        self.file_handler = file_handler
        self.config_manager = config_manager
        
        # 添加一个标记变量，用于防止表格刷新时触发循环事件
        self._processing_update = False
        
        # 初始化分类列表
        self.categories = ["画图", "建模", "整理文件"]
        
        # 创建主框架，减少内外边距
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建状态栏
        self.status_var = tk.StringVar()
        self.status_bar = tk.Label(root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 创建搜索栏
        self.create_search_bar()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建表格
        self.create_table()
        
        # 创建统计信息栏
        self.create_statistics_bar()
        
        # 创建菜单栏
        self.create_menu_bar()
        
    def create_search_bar(self):
        """创建搜索栏"""
        search_frame = tk.Frame(self.main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 5))  # 减少下边距
        
        search_label = tk.Label(search_frame, text="搜索:")
        search_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
    def create_toolbar(self):
        """创建工具栏，使用图标按钮并左对齐"""
        toolbar_frame = tk.Frame(self.main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 5))  # 减少下边距
        
        # 确保中文正常显示
        default_font = tk.font.nametofont("TkDefaultFont")
        default_font.configure(family="SimHei", size=10)
        self.root.option_add("*Font", default_font)
        
        # 加载图标文件
        icon_path = os.path.join(os.path.dirname(__file__), '..', '..', 'ICON')
        
        # 添加项目按钮 - 使用图标
        self.add_icon = tk.PhotoImage(file=os.path.join(icon_path, 'add.png'))
        self.add_btn = ttk.Button(toolbar_frame, image=self.add_icon, command=self.on_add_item, width=30)
        self.add_btn.pack(side=tk.LEFT, padx=(0, 5))
        # 添加工具提示
        self.add_btn.bind('<Enter>', lambda e: self.status_var.set('添加项目 (Ctrl+A)'))
        self.add_btn.bind('<Leave>', lambda e: self.status_var.set(''))
        
        # 删除选中按钮 - 使用图标
        self.del_icon = tk.PhotoImage(file=os.path.join(icon_path, 'del.png'))
        self.remove_btn = ttk.Button(toolbar_frame, image=self.del_icon, command=self.on_remove_item, width=30)
        self.remove_btn.pack(side=tk.LEFT)
        # 添加工具提示
        self.remove_btn.bind('<Enter>', lambda e: self.status_var.set('删除选中项目 (Delete)'))
        self.remove_btn.bind('<Leave>', lambda e: self.status_var.set(''))
        
        # 添加空白区域，使按钮左对齐
        space_frame = tk.Frame(toolbar_frame)
        space_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
    def create_table(self):
        """创建表格，根据需求调整列宽和对齐方式"""
        # 创建一个带有滚动条的框架
        table_frame = tk.Frame(self.main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建垂直滚动条
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建水平滚动条
        hsb = ttk.Scrollbar(table_frame, orient="horizontal")
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 创建表格
        self.table = ttk.Treeview(table_frame, columns=('content', 'completed', 'priority', 'due_date', 'category'),
                                 show='headings', yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # 设置表格和单元格的样式，通过增加边框来实现网格线效果
        style = ttk.Style()
        # 增加边框宽度和样式以创建更明显的网格效果
        style.configure('Treeview',
                        rowheight=30,  # 增加行高以避免文字被裁切
                        borderwidth=2,
                        relief='solid',
                        background='#ffffff',
                        fieldbackground='#ffffff',
                        foreground='#000000',
                        font=('SimHei', 10))  # 确保中文字体正确设置
        # 增强表头样式，确保标题文字可见
        style.configure('Treeview.Heading',
                        borderwidth=2,
                        relief='solid',
                        background='#e0e0e0',
                        font=('SimHei', 10, 'bold'),
                        foreground='black')  # 添加粗体和黑色文字以确保标题可见
        # 配置选中状态的样式
        style.map('Treeview',
                  background=[('selected', '#c1e1c1')],
                  foreground=[('selected', '#000000')],
                  borderwidth=[('selected', 2)])
        
        # 配置列，按照需求设置宽度和对齐方式
        # 1. 右边四个栏（完成状态、优先级、截止日期、分类），默认右对齐，吸附于窗口右侧
        # 2. 固定字符宽度的列：完成状态、优先级、截止日期
        # 3. 分类根据用户输入的文字自动计算宽度，默认三个汉字宽度
        # 4. 项目内容根据右边四个栏的宽度自动适配最大宽度
        
        # 完成状态 - 固定四个汉字宽度，右对齐
        self.table.column("completed", width=72, anchor="e")  # 4个汉字宽度
        
        # 优先级 - 固定三个汉字宽度，右对齐
        self.table.column("priority", width=54, anchor="e")  # 3个汉字宽度
        
        # 截止日期 - 固定七个汉字宽度，右对齐
        self.table.column("due_date", width=126, anchor="e")  # 7个汉字宽度
        
        # 分类 - 固定十个英文字符宽度，右对齐
        self.table.column("category", width=90, anchor="e")  # 10个英文字符宽度
        
        # 项目内容 - 自动适配最大宽度，左对齐
        self.table.column("content", width=150, anchor="w", stretch=True)
        
        # 设置列标题
        self.table.heading("content", text="项目内容")
        self.table.heading("completed", text="完成状态")
        self.table.heading("priority", text="优先级")
        self.table.heading("due_date", text="截止日期")
        self.table.heading("category", text="分类")
        
        # 配置滚动条
        vsb.config(command=self.table.yview)
        hsb.config(command=self.table.xview)
        
        # 绑定双击事件来编辑项目
        self.table.bind("<Double-1>", self.on_item_double_click)
        
        # 绑定选择变化事件
        self.table.bind("<<TreeviewSelect>>", self.on_selection_change)
        
        # 添加格子化样式 - 确保文字正确显示不被裁切
        style = ttk.Style()
        # 创建新样式
        style.configure("Custom.Treeview",
                        rowheight=30,  # 增加行高以避免文字被裁切
                        borderwidth=1,
                        relief="solid",
                        font=('SimHei', 10),
                        foreground='black',
                        background='white',
                        fieldbackground='white')
        # 应用样式
        self.table.configure(style="Custom.Treeview")
        # 添加水平和垂直分隔线效果
        style.configure("Custom.Treeview.Heading",
                        borderwidth=1,
                        relief="solid",
                        font=('SimHei', 10),
                        foreground='black')
        
        # 显示表格
        self.table.pack(fill=tk.BOTH, expand=True)
        
        # 绑定单击事件用于显示下拉菜单
        # 为完成状态列绑定单击事件，显示完成状态下拉菜单
        self.table.tag_bind('completed_cell', '<Button-1>', self.on_cell_click)
        # 为优先级列绑定单击事件，显示优先级下拉菜单
        self.table.tag_bind('priority_cell', '<Button-1>', self.on_cell_click)
        # 为截止日期列绑定单击事件，显示日期下拉菜单
        self.table.tag_bind('date_cell', '<Button-1>', self.on_cell_click)
        # 为分类列绑定单击事件，显示分类下拉菜单
        self.table.tag_bind('category_cell', '<Button-1>', self.on_cell_click)
        
    def create_statistics_bar(self):
        """创建统计信息栏"""
        stats_frame = tk.Frame(self.main_frame)
        stats_frame.pack(fill=tk.X, pady=(5, 0))  # 减少上边距
        
        self.stats_var = tk.StringVar()
        self.stats_label = tk.Label(stats_frame, textvariable=self.stats_var)
        self.stats_label.pack(side=tk.LEFT)
        
    def create_menu_bar(self):
        """创建菜单栏"""
        menu_bar = tk.Menu(self.root)
        
        # 文件菜单
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="新建", command=self.on_new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="打开", command=self.on_open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="保存", command=self.on_save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="另存为", command=self.on_save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="导出为CSV", command=self.on_export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 编辑菜单
        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(label="添加项目", command=self.on_add_item, accelerator="Ctrl+A")
        edit_menu.add_command(label="删除选中", command=self.on_remove_item, accelerator="Delete")
        edit_menu.add_separator()
        edit_menu.add_command(label="全选", command=self.on_select_all, accelerator="Ctrl+A")
        edit_menu.add_command(label="全不选", command=self.on_deselect_all)
        edit_menu.add_command(label="反选", command=self.on_invert_selection)
        edit_menu.add_separator()
        edit_menu.add_command(label="标记为完成", command=lambda: self.on_mark_selected(True))
        edit_menu.add_command(label="标记为未完成", command=lambda: self.on_mark_selected(False))
        
        # 帮助菜单
        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="关于", command=self.on_about)
        
        # 添加菜单到菜单栏
        menu_bar.add_cascade(label="文件", menu=file_menu)
        menu_bar.add_cascade(label="编辑", menu=edit_menu)
        menu_bar.add_cascade(label="帮助", menu=help_menu)
        
        # 设置菜单栏
        self.root.config(menu=menu_bar)
        
        # 绑定快捷键
        self.root.bind("<Control-n>", lambda event: self.on_new_file())
        self.root.bind("<Control-o>", lambda event: self.on_open_file())
        self.root.bind("<Control-s>", lambda event: self.on_save_file())
        self.root.bind("<Control-Shift-S>", lambda event: self.on_save_as_file())
        self.root.bind("<Control-a>", lambda event: self.on_select_all())
        self.root.bind("<Delete>", lambda event: self.on_remove_item())
        # 按Enter键打开添加任务窗口
        self.root.bind("<Return>", lambda event: self.on_add_item())
        
    def populate_table(self):
        """填充表格数据"""
        # 清空表格
        for item in self.table.get_children():
            self.table.delete(item)
        
        # 添加数据，并为不同列的单元格添加标签，以便绑定单击事件
        for index, item in enumerate(self.checklist_manager.checklist_data):
            completed = "✓" if item.get('completed', False) else ""
            # 为每列添加相应的标签
            tags = ['completed_cell', 'priority_cell', 'date_cell', 'category_cell']
            self.table.insert("", "end", iid=str(index), values=(
                item.get('content', ''),
                completed,
                item.get('priority', '中'),
                item.get('due_date', ''),
                item.get('category', '未分类')
            ), tags=tags)
        
    def update_statistics(self):
        """更新统计信息"""
        stats = self.checklist_manager.get_statistics()
        if stats['total'] > 0:
            self.stats_var.set(f"总计: {stats['total']} 项 | 已完成: {stats['completed']} 项 | 完成率: {stats['completion_rate']:.1f}%")
        else:
            self.stats_var.set("暂无项目数据")
        
    def on_search(self, event=None):
        """搜索功能"""
        keyword = self.search_var.get()
        filtered_data = self.checklist_manager.search_items(keyword)
        
        # 清空表格
        for item in self.table.get_children():
            self.table.delete(item)
        
        # 添加过滤后的数据
        for index, item in enumerate(filtered_data):
            completed = "✓" if item.get('completed', False) else ""
            self.table.insert("", "end", iid=f"search_{index}", values=(
                item.get('content', ''),
                completed,
                item.get('priority', '中'),
                item.get('due_date', ''),
                item.get('category', '未分类')
            ))
        
    def on_item_double_click(self, event):
        """双击编辑项目"""
        region = self.table.identify_region(event.x, event.y)
        if region == "cell":
            row_id = self.table.identify_row(event.y)
            column = self.table.identify_column(event.x)
            
            # 获取当前值
            current_values = self.table.item(row_id, "values")
            current_value = current_values[int(column[1:])-1]
            
            # 如果是搜索结果，不允许编辑
            if row_id.startswith("search_"):
                messagebox.showinfo("提示", "请在原始列表中编辑项目")
                return
            
            # 获取列名
            column_index = int(column[1:])-1
            column_names = ["content", "completed", "priority", "due_date", "category"]
            column_name = column_names[column_index]
            
            # 获取项目索引
            item_index = int(row_id)
            
            # 处理不同列的编辑 - 只处理项目内容列，其他列通过单击触发下拉菜单
            if column_name == "content":
                # 项目内容 - 保持原有输入框方式
                new_value = simpledialog.askstring("编辑", f"请输入新的{column_names[column_index]}:", 
                                                 initialvalue=current_value)
                if new_value is not None:
                    self.checklist_manager.update_item(int(row_id), column_name, new_value)
                    self.populate_table()
                    self.update_statistics()
                    self.show_status_message(f"{column_names[column_index]}已更新")
            else:
                # 对于其他列，使用与单击事件相同的处理逻辑
                self.on_cell_click(event)
    
    def on_cell_click(self, event):
        """处理单元格单击事件，用于下拉菜单"""
        # 如果正在处理更新（表格刷新中），不触发任何下拉菜单
        if self._processing_update:
            return
            
        region = self.table.identify_region(event.x, event.y)
        if region == "cell":
            row_id = self.table.identify_row(event.y)
            column = self.table.identify_column(event.x)
            
            # 获取当前值
            current_values = self.table.item(row_id, "values")
            current_value = current_values[int(column[1:])-1]
            
            # 如果是搜索结果，不允许编辑
            if row_id.startswith("search_"):
                return
            
            # 获取列名
            column_index = int(column[1:])-1
            column_names = ["content", "completed", "priority", "due_date", "category"]
            column_name = column_names[column_index]
            
            # 获取项目索引
            item_index = int(row_id)
            
            # 根据列名调用相应的下拉菜单方法
            if column_name == "completed":
                # 完成状态不需要下拉菜单，直接切换状态
                new_completed = not (current_value == "✓")
                self.update_completed(item_index, new_completed)
            elif column_name == "priority":
                self.show_priority_dropdown(row_id, column, item_index, current_value)
            elif column_name == "due_date":
                self.show_date_dropdown(row_id, column, item_index, current_value)
            elif column_name == "category":
                self.show_category_dropdown(row_id, column, item_index, current_value)
    
    def _reset_date_processing_flag(self):
        """重置日期处理标记"""
        self._processing_date = False
    
    def _reset_category_processing_flag(self):
        """重置分类处理标记"""
        self._processing_category = False
    
    def _reset_update_flag(self):
        """重置更新处理标记"""
        self._processing_update = False

    def update_completed(self, item_index, completed):
        """更新完成状态"""
        self.checklist_manager.update_item(item_index, "completed", completed)
        self.populate_table()
        self.update_statistics()
        self.show_status_message("项目状态已更新")
    
    def show_priority_dropdown(self, row_id, column, item_index, current_value):
        """显示优先级下拉菜单"""
        # 获取单元格位置
        x, y, width, height = self.table.bbox(row_id, column)
        
        # 创建下拉菜单
        self.priority_menu = tk.Menu(self.table, tearoff=0)
        
        # 创建一个变量来跟踪选择状态
        self.priority_var = tk.StringVar()
        self.priority_var.set(current_value)
        
        # 添加选项
        priorities = ["低", "中", "高"]
        for priority in priorities:
            self.priority_menu.add_radiobutton(label=priority, 
                                             value=priority,
                                             variable=self.priority_var,
                                             command=lambda p=priority: 
                                                 self._delayed_execute(self.update_priority, item_index, p))
        
        # 在单元格位置显示下拉菜单
        self.priority_menu.post(self.table.winfo_rootx() + x, self.table.winfo_rooty() + y + height)
        
        # 添加小延迟让菜单完全显示
        self.root.after(50)
        
    def update_priority(self, item_index, priority):
        """更新优先级"""
        # 设置标记，防止表格刷新时触发循环事件
        self._processing_update = True
        
        self.checklist_manager.update_item(item_index, "priority", priority)
        self.populate_table()
        self.update_statistics()
        self.show_status_message("优先级已更新")
        
        # 表格刷新完成后，使用after来延迟重置标记，确保所有事件都已处理完毕
        self.root.after(100, self._reset_update_flag)
    
    def show_date_dropdown(self, row_id, column, item_index, current_value):
        """显示日期选择下拉菜单"""
        # 如果正在处理更新（表格刷新中），不显示日历
        if hasattr(self, '_processing_date') and self._processing_date:
            return
        
        # 获取单元格位置
        x, y, width, height = self.table.bbox(row_id, column)
        
        # 在单元格位置附近打开日历窗口
        calendar_dialog = Calendar(self.table, x, y, width, height)
        self.root.wait_window(calendar_dialog.top)
        
        if calendar_dialog.result:
            # 设置标记，防止表格刷新时触发循环事件
            self._processing_date = True
            
            self.checklist_manager.update_item(item_index, "due_date", calendar_dialog.result)
            self.populate_table()
            self.update_statistics()
            self.show_status_message("截止日期已更新")
            
            # 表格刷新完成后，使用after来延迟重置标记，确保所有事件都已处理完毕
            self.root.after(100, self._reset_date_processing_flag)
    
    def _delayed_execute(self, func, *args, **kwargs):
        """延迟执行函数，确保菜单有足够时间关闭"""
        def execute():
            func(*args, **kwargs)
        # 使用小延迟确保菜单有足够时间关闭
        self.root.after(100, execute)
        
    def show_category_dropdown(self, row_id, column, item_index, current_value):
        """显示分类下拉菜单"""
        # 如果正在处理更新（表格刷新中），不显示分类菜单
        if hasattr(self, '_processing_category') and self._processing_category:
            return
        
        # 获取单元格位置
        x, y, width, height = self.table.bbox(row_id, column)
        
        # 创建下拉菜单
        menu = tk.Menu(self.root, tearoff=0)
        
        # 添加分类选项
        for category in self.categories:
            menu.add_command(label=category,
                           command=lambda c=category: 
                               self._delayed_execute(self.update_category, item_index, c))
        
        # 添加分隔线
        menu.add_separator()
        
        # 添加操作按钮
        menu.add_command(label="添加分类", 
                       command=lambda: 
                           self._delayed_execute(self.add_category, item_index))
        menu.add_command(label="删除分类", 
                       command=lambda: 
                           self._delayed_execute(self.remove_category, item_index, current_value))
        
        # 在单元格位置显示下拉菜单
        menu.post(self.table.winfo_rootx() + x, self.table.winfo_rooty() + y + height)
        
        # 关键修复：确保菜单在选择项目后能正确关闭
        # 1. 给菜单绑定失去焦点事件自动隐藏
        def on_menu_unpost(event=None):
            try:
                menu.unpost()
            except Exception:
                pass
        
        # 2. 为了确保兼容性，使用after一小段时间后检查菜单是否还在显示
        self.root.after(10, on_menu_unpost)
    
    def update_category(self, item_index, category):
        """更新分类"""
        # 设置标记，防止表格刷新时触发循环事件
        self._processing_category = True
        
        self.checklist_manager.update_item(item_index, "category", category)
        self.populate_table()
        self.update_statistics()
        self.show_status_message("分类已更新")
        
        # 表格刷新完成后，使用after来延迟重置标记，确保所有事件都已处理完毕
        self.root.after(100, self._reset_category_processing_flag)
    
    def add_category(self, item_index):
        """添加新分类"""
        # 创建自定义对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加分类")
        dialog.transient(self.root)
        
        # 设置对话框大小 - 更小更紧凑
        dialog.geometry("260x100+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 130,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 50
        ))
        
        # 禁用对话框调整大小
        dialog.resizable(False, False)
        
        # 添加标签 - 减少上下边距
        label = tk.Label(dialog, text="请输入新分类名称:", padx=10, pady=5)
        label.pack(fill=tk.X, padx=5)
        
        # 添加输入框 - 减少上下边距
        entry_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=entry_var, width=25)
        entry.pack(pady=2, padx=10)
        entry.focus_set()
        
        # 添加按钮框架 - 居中显示按钮
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=5)
        
        # 添加确认按钮和取消按钮 - 紧凑布局
        def on_ok():
            new_category = entry_var.get()
            dialog.destroy()
            if new_category and new_category.strip():
                new_category = new_category.strip()
                if new_category not in self.categories:
                    self.categories.append(new_category)
                    self.update_category(item_index, new_category)
                    self.show_status_message(f"已添加新分类: {new_category}")
                else:
                    messagebox.showinfo("提示", "该分类已存在")
        
        # 创建一个内部框架来居中按钮
        inner_frame = tk.Frame(button_frame)
        inner_frame.pack()
        
        cancel_button = tk.Button(inner_frame, text="取消", command=dialog.destroy, width=8)
        cancel_button.pack(side=tk.LEFT, padx=3)
        
        ok_button = tk.Button(inner_frame, text="确定", command=on_ok, width=8)
        ok_button.pack(side=tk.LEFT, padx=3)
        
        # 绑定Enter和Escape键
        dialog.bind("<Return>", lambda event: on_ok())
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        
        # 确保对话框获取焦点并正确处理鼠标事件
        dialog.focus_set()
    
    def remove_category(self, item_index, current_value):
        """删除分类"""
        if current_value in self.categories and len(self.categories) > 1:
            if messagebox.askyesno("确认删除", f"确定要删除分类 '{current_value}' 吗？"):
                self.categories.remove(current_value)
                # 将使用该分类的项目设置为默认分类
                default_category = self.categories[0] if self.categories else "未分类"
                self.update_category(item_index, default_category)
                self.show_status_message(f"已删除分类: {current_value}")
        else:
            messagebox.showinfo("提示", "至少需要保留一个分类")
        
    def on_selection_change(self, event=None):
        """选择变化事件"""
        # 这里可以添加选择变化后的处理逻辑
        pass
        
    def on_add_item(self):
        """添加项目"""
        dialog = AddItemDialog(self.root)
        self.root.wait_window(dialog.top)
        
        if dialog.result:
            items = dialog.content.split("\n")
            for item in items:
                item = item.strip()
                if item:
                    self.checklist_manager.add_item(
                        item,
                        dialog.completed,
                        dialog.priority,
                        dialog.due_date,
                        dialog.category
                    )
            
            self.populate_table()
            self.update_statistics()
            self.show_status_message(f"成功添加 {len([i for i in items if i.strip()])} 个项目")
        
    def on_remove_item(self):
        """删除选中项目"""
        selected_items = self.table.selection()
        
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的项目")
            return
        
        # 过滤掉搜索结果
        valid_items = [item for item in selected_items if not item.startswith("search_")]
        if not valid_items:
            messagebox.showinfo("提示", "请在原始列表中选择项目进行删除")
            return
        
        # 直接删除项目，不弹出确认对话框
        indices = [int(item) for item in valid_items]
        self.checklist_manager.remove_items(indices)
            
        self.populate_table()
        self.update_statistics()
        self.show_status_message(f"成功删除 {len(valid_items)} 个项目")
        
    def on_select_all(self):
        """全选"""
        for item in self.table.get_children():
            self.table.selection_add(item)
        
    def on_deselect_all(self):
        """全不选"""
        self.table.selection_remove(self.table.selection())
        
    def on_invert_selection(self):
        """反选"""
        current_selection = set(self.table.selection())
        all_items = set(self.table.get_children())
        
        # 取消选择已选中的项目
        for item in current_selection:
            self.table.selection_remove(item)
        
        # 选择未选中的项目
        for item in all_items - current_selection:
            self.table.selection_add(item)
        
    def on_mark_selected(self, completed):
        """标记选中的项目为完成或未完成"""
        selected_items = self.table.selection()
        
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要标记的项目")
            return
        
        # 过滤掉搜索结果
        valid_items = [item for item in selected_items if not item.startswith("search_")]
        if not valid_items:
            messagebox.showinfo("提示", "请在原始列表中选择项目进行标记")
            return
        
        # 将选中的行ID转换为索引
        indices = [int(item) for item in valid_items]
        self.checklist_manager.mark_completed(indices, completed)
        
        self.populate_table()
        self.update_statistics()
        status = "已完成" if completed else "未完成"
        self.show_status_message(f"成功将 {len(valid_items)} 个项目标记为{status}")
        
    def on_new_file(self):
        """新建文件"""
        if self.checklist_manager.is_modified:
            reply = messagebox.askyesnocancel("提示", "当前清单有未保存的修改，是否保存？")
            if reply is None:  # Cancel
                return
            elif reply:  # Yes
                if not self.file_handler.save():
                    return
        
        self.checklist_manager.load_default_data()
        self.checklist_manager.filename = None
        self.populate_table()
        self.update_statistics()
        self.show_status_message("已创建新的清单")
        
    def on_open_file(self):
        """打开文件"""
        if self.file_handler.open_file():
            self.populate_table()
            self.update_statistics()
            filename = os.path.basename(self.checklist_manager.filename)
            self.show_status_message(f"成功打开清单文件: {filename}")
        
    def on_save_file(self):
        """保存文件"""
        if self.file_handler.save():
            filename = os.path.basename(self.checklist_manager.filename) if self.checklist_manager.filename else "未命名"
            self.show_status_message(f"清单已保存到: {filename}")
        
    def on_save_as_file(self):
        """另存为"""
        if self.file_handler.save_as():
            filename = os.path.basename(self.checklist_manager.filename)
            self.show_status_message(f"清单已保存到: {filename}")
        
    def on_export_csv(self):
        """导出为CSV"""
        if self.file_handler.export_to_csv():
            self.show_status_message("数据已成功导出为CSV格式")
        
    def on_about(self):
        """关于对话框"""
        messagebox.showinfo("关于", "Dolist_1.0\n\n一个简单的清单管理工具\n使用tkinter开发")
        
    def show_status_message(self, message):
        """显示状态栏消息"""
        self.status_var.set(message)
        # 5秒后清除消息
        self.root.after(5000, lambda: self.status_var.set(""))