import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from dolist.ui.add_item_dialog import AddItemDialog

class MainWindow:
    def __init__(self, root, checklist_manager, file_handler, config_manager):
        self.root = root
        self.checklist_manager = checklist_manager
        self.file_handler = file_handler
        self.config_manager = config_manager
        
        # 创建主框架
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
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
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        search_label = tk.Label(search_frame, text="搜索:")
        search_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
    def create_toolbar(self):
        """创建工具栏"""
        toolbar_frame = tk.Frame(self.main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 创建左侧空白区域以居中按钮
        left_space = tk.Frame(toolbar_frame, width=200)
        left_space.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.add_btn = tk.Button(toolbar_frame, text="添加项目", width=12, command=self.on_add_item)
        self.add_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.remove_btn = tk.Button(toolbar_frame, text="删除选中", width=12, command=self.on_remove_item)
        self.remove_btn.pack(side=tk.LEFT)
        
        # 创建右侧空白区域以居中按钮
        right_space = tk.Frame(toolbar_frame)
        right_space.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
    def create_table(self):
        """创建表格"""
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
        self.table = ttk.Treeview(table_frame, columns=("content", "completed", "priority", "due_date", "category"),
                                 show="headings", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # 配置列
        self.table.column("content", width=300, anchor="w")
        self.table.column("completed", width=100, anchor="center")
        self.table.column("priority", width=80, anchor="center")
        self.table.column("due_date", width=120, anchor="center")
        self.table.column("category", width=120, anchor="center")
        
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
        
        # 显示表格
        self.table.pack(fill=tk.BOTH, expand=True)
        
    def create_statistics_bar(self):
        """创建统计信息栏"""
        stats_frame = tk.Frame(self.main_frame)
        stats_frame.pack(fill=tk.X, pady=(10, 0))
        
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
        
    def populate_table(self):
        """填充表格数据"""
        # 清空表格
        for item in self.table.get_children():
            self.table.delete(item)
        
        # 添加数据
        for index, item in enumerate(self.checklist_manager.checklist_data):
            completed = "✓" if item.get('completed', False) else ""
            self.table.insert("", "end", iid=str(index), values=(
                item.get('content', ''),
                completed,
                item.get('priority', '中'),
                item.get('due_date', ''),
                item.get('category', '未分类')
            ))
        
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
            current_value = self.table.item(row_id, "values")[int(column[1:])-1]
            
            # 如果是搜索结果，不允许编辑
            if row_id.startswith("search_"):
                messagebox.showinfo("提示", "请在原始列表中编辑项目")
                return
            
            # 获取列名
            column_index = int(column[1:])-1
            column_names = ["content", "completed", "priority", "due_date", "category"]
            column_name = column_names[column_index]
            
            # 处理不同列的编辑
            if column_name == "completed":
                # 切换完成状态
                new_value = not (current_value == "✓")
                self.checklist_manager.update_item(int(row_id), "completed", new_value)
                self.populate_table()
                self.update_statistics()
                self.show_status_message("项目状态已更新")
            else:
                # 对于其他列，使用输入框
                new_value = simpledialog.askstring("编辑", f"请输入新的{column_names[column_index]}:", 
                                                 initialvalue=current_value)
                if new_value is not None:
                    self.checklist_manager.update_item(int(row_id), column_name, new_value)
                    self.populate_table()
                    self.update_statistics()
                    self.show_status_message(f"{column_names[column_index]}已更新")
        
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
        
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除选中的 {len(valid_items)} 个项目吗？"):
            # 将选中的行ID转换为索引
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