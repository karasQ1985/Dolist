import os
import json
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QDialog, QLabel,
    QTextEdit, QMessageBox, QHeaderView, QAbstractItemView, QFileDialog,
    QMenuBar, QMenu, QComboBox, QDateEdit, QLineEdit
)
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import Qt, QDate

class ChecklistApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 设置窗口标题和大小
        self.setWindowTitle('Dolist_1.0')
        self.resize(800, 600)
        
        # 加载并设置窗口图标
        icon_path = os.path.join(os.path.dirname(__file__), 'ICON', 'LOGO.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 初始化数据
        self.checklist_data = []
        self.filename = None  # 初始化为None，让用户自行选择保存位置
        self.is_modified = False  # 跟踪文件是否有未保存的修改
        self.recent_files = []  # 最近打开的文件历史记录
        
        # 创建状态栏
        self.statusBar().showMessage('就绪')
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 加载默认数据
        self.load_default_data()
        
        # 创建界面
        self.init_ui()
        
        # 更新窗口标题
        self.update_window_title()
        
        # 显示界面
        self.show()

    def show_status_message(self, message):
        """在状态栏显示消息，并在5秒后自动清除"""
        self.statusBar().showMessage(message)
        # 5秒后清除消息
        from PySide6.QtCore import QTimer
        QTimer.singleShot(5000, lambda: self.statusBar().clearMessage())

    def create_menu_bar(self):
        # 创建菜单栏
        menubar = self.menuBar()
        
        # 创建文件菜单
        file_menu = menubar.addMenu('文件')
        
        # 创建新建动作
        new_action = QAction('新建', self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.on_new_file)
        file_menu.addAction(new_action)
        
        # 创建打开动作
        open_action = QAction('打开', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.on_open_file)
        file_menu.addAction(open_action)
        
        # 创建最近文件子菜单
        self.recent_menu = file_menu.addMenu('最近文件')
        self.update_recent_menu()
        
        # 添加分隔符
        file_menu.addSeparator()
        
        # 创建保存动作
        save_action = QAction('保存', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.on_save)
        file_menu.addAction(save_action)
        
        # 创建另存为动作
        save_as_action = QAction('另存为', self)
        save_as_action.setShortcut('Ctrl+Shift+S')
        save_as_action.triggered.connect(self.on_save_as)
        file_menu.addAction(save_as_action)
        
        # 添加导出功能
        export_menu = file_menu.addMenu('导出')
        export_csv_action = QAction('导出为CSV', self)
        export_csv_action.triggered.connect(lambda: self.export_data('csv'))
        export_menu.addAction(export_csv_action)
        
        # 添加分隔符
        file_menu.addSeparator()
        
        # 创建结束动作
        exit_action = QAction('结束', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 创建编辑菜单
        edit_menu = menubar.addMenu('编辑')
        
        # 添加批量操作功能
        select_all_action = QAction('全选', self)
        select_all_action.setShortcut('Ctrl+A')
        select_all_action.triggered.connect(self.on_select_all)
        edit_menu.addAction(select_all_action)
        
        deselect_all_action = QAction('全不选', self)
        deselect_all_action.triggered.connect(self.on_deselect_all)
        edit_menu.addAction(deselect_all_action)
        
        invert_selection_action = QAction('反选', self)
        invert_selection_action.triggered.connect(self.on_invert_selection)
        edit_menu.addAction(invert_selection_action)
        
        # 添加分隔符
        edit_menu.addSeparator()
        
        # 添加标记完成/未完成功能
        mark_completed_action = QAction('标记为已完成', self)
        mark_completed_action.triggered.connect(lambda: self.mark_selected(True))
        edit_menu.addAction(mark_completed_action)
        
        mark_uncompleted_action = QAction('标记为未完成', self)
        mark_uncompleted_action.triggered.connect(lambda: self.mark_selected(False))
        edit_menu.addAction(mark_uncompleted_action)
    
    def update_recent_menu(self):
        """更新最近文件菜单"""
        self.recent_menu.clear()
        if not self.recent_files:
            self.recent_menu.addAction('无最近文件').setEnabled(False)
        else:
            for file_path in self.recent_files[:5]:  # 只显示最近5个文件
                action = QAction(os.path.basename(file_path), self)
                action.triggered.connect(lambda checked, path=file_path: self.open_recent_file(path))
                self.recent_menu.addAction(action)
    
    def open_recent_file(self, file_path):
        """打开最近的文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.checklist_data = json.load(f)
            self.filename = file_path
            self.is_modified = False
            self.populate_table()
            self.update_window_title()
            self.show_status_message(f'成功打开清单文件: {os.path.basename(file_path)}')
        except Exception as e:
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Critical)
            msg_box.setWindowTitle('错误')
            msg_box.setText(f'打开文件失败: {str(e)}')
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
            msg_box.exec()
    
    def update_window_title(self):
        """根据文件保存状态更新窗口标题"""
        base_title = 'Dolist_1.0'
        if self.filename is None:
            # 文件未命名时显示"未命名"
            title = f'{base_title} - 未命名'
        else:
            # 文件已命名时显示文件名
            filename = os.path.basename(self.filename)
            title = f'{base_title} - {filename}'
        
        # 如果有未保存的修改，添加星号标记
        if self.is_modified:
            title = f'{title} *'
            
        self.setWindowTitle(title)
        
    def on_new_file(self):
        # 提示用户是否保存当前文件，只有在有未保存修改时才提示
        if self.is_modified:
            reply = QMessageBox.question(
                self, '提示', '当前清单有未保存的修改，是否保存？',
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel, QMessageBox.Cancel
            )
            
            if reply == QMessageBox.Cancel:
                return
            elif reply == QMessageBox.Yes:
                self.on_save()
        
        # 重置数据
        self.checklist_data = []
        self.filename = None
        self.is_modified = False
        self.load_default_data()
        self.populate_table()
        # 更新窗口标题
        self.update_window_title()
    
    def init_ui(self):
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建搜索栏
        search_layout = QHBoxLayout()
        search_label = QLabel('搜索:')
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('输入关键词搜索...')
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        main_layout.addLayout(search_layout)
        
        # 创建工具栏，只保留添加项目和删除选中按钮
        toolbar = QHBoxLayout()
        
        # 创建并设置按钮样式，使其更美观
        add_btn = QPushButton('添加项目')
        add_btn.clicked.connect(self.on_add_item)
        add_btn.setMinimumWidth(120)
        
        remove_btn = QPushButton('删除选中')
        remove_btn.clicked.connect(self.on_remove_item)
        remove_btn.setMinimumWidth(120)
        
        # 使用伸缩因子让按钮居中显示
        toolbar.addStretch()
        toolbar.addWidget(add_btn)
        toolbar.addSpacing(10)
        toolbar.addWidget(remove_btn)
        toolbar.addStretch()
        
        main_layout.addLayout(toolbar)
        
        # 创建清单表格
        self.table = QTableWidget()
        self.table.setColumnCount(5)  # 增加到5列：内容、完成状态、优先级、截止日期、分类
        self.table.setHorizontalHeaderLabels(['项目内容', '完成状态', '优先级', '截止日期', '分类'])
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        # 设置选择模式
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        
        # 连接表格单元格变化信号，用于检测修改
        self.table.itemChanged.connect(self.on_item_changed)
        
        main_layout.addWidget(self.table)
        
        # 创建统计信息栏
        stats_layout = QHBoxLayout()
        self.stats_label = QLabel('')
        stats_layout.addWidget(self.stats_label)
        stats_layout.addStretch()
        main_layout.addLayout(stats_layout)
        
        # 填充数据
        self.populate_table()
        
        # 更新统计信息
        self.update_statistics()
        
    def on_search(self, text):
        """搜索功能实现"""
        if not text:
            # 如果搜索框为空，显示所有项目
            self.populate_table()
            return
            
        # 过滤数据
        filtered_data = []
        for item in self.checklist_data:
            # 搜索项目内容
            if text.lower() in item.get('content', '').lower():
                filtered_data.append(item)
            # 搜索分类
            elif 'category' in item and text.lower() in item['category'].lower():
                filtered_data.append(item)
        
        # 临时保存原始数据
        original_data = self.checklist_data.copy()
        
        # 显示过滤后的数据
        self.checklist_data = filtered_data
        self.populate_table()
        
        # 恢复原始数据
        self.checklist_data = original_data
        
    def update_statistics(self):
        """更新统计信息"""
        total = len(self.checklist_data)
        completed = sum(1 for item in self.checklist_data if item.get('completed', False))
        
        if total > 0:
            completion_rate = (completed / total) * 100
            stats_text = f'总计: {total} 项 | 已完成: {completed} 项 | 完成率: {completion_rate:.1f}%'
        else:
            stats_text = '暂无项目数据'
        
        self.stats_label.setText(stats_text)
    
    def on_item_changed(self, item):
        """当表格项发生变化时调用 - 修复数据同步问题"""
        row = item.row()
        col = item.column()
        
        if row < len(self.checklist_data):
            # 更新对应的数据
            if col == 0:  # 项目内容
                self.checklist_data[row]['content'] = item.text()
            elif col == 1:  # 完成状态
                self.checklist_data[row]['completed'] = (item.checkState() == Qt.Checked)
            elif col == 2:  # 优先级
                self.checklist_data[row]['priority'] = item.text()
            elif col == 3:  # 截止日期
                self.checklist_data[row]['due_date'] = item.text()
            elif col == 4:  # 分类
                self.checklist_data[row]['category'] = item.text()
        
        # 设置修改标志为True
        self.is_modified = True
        # 更新窗口标题
        self.update_window_title()
        # 更新统计信息
        self.update_statistics()
        
    def populate_table(self):
        # 临时断开信号连接，避免在填充数据时触发itemChanged
        self.table.itemChanged.disconnect(self.on_item_changed)
        
        # 清空表格
        self.table.setRowCount(0)
        
        # 添加数据行
        for item in self.checklist_data:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # 添加项目内容
            content_item = QTableWidgetItem(item.get('content', ''))
            self.table.setItem(row, 0, content_item)
            
            # 添加完成状态复选框
            completed_item = QTableWidgetItem()
            completed_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            if item.get('completed', False):
                completed_item.setCheckState(Qt.Checked)
            else:
                completed_item.setCheckState(Qt.Unchecked)
            self.table.setItem(row, 1, completed_item)
            
            # 添加优先级
            priority_item = QTableWidgetItem(item.get('priority', '中'))
            self.table.setItem(row, 2, priority_item)
            
            # 添加截止日期
            due_date_item = QTableWidgetItem(item.get('due_date', ''))
            self.table.setItem(row, 3, due_date_item)
            
            # 添加分类
            category_item = QTableWidgetItem(item.get('category', '未分类'))
            self.table.setItem(row, 4, category_item)
        
        # 重新连接信号
        self.table.itemChanged.connect(self.on_item_changed)
        
        # 更新统计信息
        self.update_statistics()
        
    def load_default_data(self):
        # 加载默认示例数据
        self.checklist_data = [
            {'content': '示例任务1', 'completed': False, 'priority': '中', 'due_date': '', 'category': '未分类'},
            {'content': '示例任务2', 'completed': True, 'priority': '高', 'due_date': '', 'category': '未分类'}
        ]
        # 加载默认数据后设置为未修改状态
        self.is_modified = False
        
    def on_open_file(self):
        # 提示用户是否保存当前文件，只有在有未保存修改时才提示
        if self.is_modified:
            reply = QMessageBox.question(
                self, '提示', '当前清单有未保存的修改，是否保存？',
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel, QMessageBox.Cancel
            )
            
            if reply == QMessageBox.Cancel:
                return
            elif reply == QMessageBox.Yes:
                self.on_save()
        
        # 打开文件对话框让用户选择要打开的JSON文件
        file_path, _ = QFileDialog.getOpenFileName(
            self, '打开清单文件', '', 'JSON文件 (*.json);;所有文件 (*)'
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.checklist_data = json.load(f)
                self.filename = file_path
                
                # 添加到最近文件列表
                if file_path in self.recent_files:
                    self.recent_files.remove(file_path)
                self.recent_files.insert(0, file_path)
                self.update_recent_menu()
                
                self.is_modified = False  # 打开新文件后设置为未修改状态
                self.populate_table()
                # 更新窗口标题
                self.update_window_title()
                # 操作成功，在状态栏显示
                self.show_status_message(f'成功打开清单文件: {os.path.basename(file_path)}')
            except Exception as e:
                # 操作失败，使用消息框但取消提示音
                msg_box = QMessageBox(self)
                msg_box.setIcon(QMessageBox.Critical)
                msg_box.setWindowTitle('错误')
                msg_box.setText(f'打开文件失败: {str(e)}')
                msg_box.setStandardButtons(QMessageBox.Ok)
                msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
                msg_box.exec()
                
    def on_add_item(self):
        # 创建自定义对话框以支持多行输入和更多选项
        class AddItemDialog(QDialog):
            def __init__(self, parent):
                super().__init__(parent)
                self.setWindowTitle('添加项目')
                self.resize(450, 350)
                
                layout = QVBoxLayout(self)
                
                # 添加项目内容
                content_label = QLabel('项目内容:')
                self.content_edit = QTextEdit()
                layout.addWidget(content_label)
                layout.addWidget(self.content_edit)
                
                # 添加完成状态选项
                status_layout = QHBoxLayout()
                status_label = QLabel('完成状态:')
                self.status_combo = QComboBox()
                self.status_combo.addItems(['未完成', '已完成'])
                status_layout.addWidget(status_label)
                status_layout.addWidget(self.status_combo)
                status_layout.addStretch()
                layout.addLayout(status_layout)
                
                # 添加优先级选项
                priority_layout = QHBoxLayout()
                priority_label = QLabel('优先级:')
                self.priority_combo = QComboBox()
                self.priority_combo.addItems(['低', '中', '高'])
                self.priority_combo.setCurrentText('中')
                priority_layout.addWidget(priority_label)
                priority_layout.addWidget(self.priority_combo)
                priority_layout.addStretch()
                layout.addLayout(priority_layout)
                
                # 添加截止日期选项
                date_layout = QHBoxLayout()
                date_label = QLabel('截止日期:')
                self.date_edit = QDateEdit()
                self.date_edit.setCalendarPopup(True)
                self.date_edit.setDate(QDate.currentDate())
                date_layout.addWidget(date_label)
                date_layout.addWidget(self.date_edit)
                date_layout.addStretch()
                layout.addLayout(date_layout)
                
                # 添加分类选项
                category_layout = QHBoxLayout()
                category_label = QLabel('分类:')
                self.category_edit = QLineEdit()
                self.category_edit.setPlaceholderText('输入分类名称')
                category_layout.addWidget(category_label)
                category_layout.addWidget(self.category_edit)
                layout.addLayout(category_layout)
                
                # 创建按钮区域
                button_layout = QHBoxLayout()
                button_layout.addStretch()
                
                ok_btn = QPushButton('确定')
                cancel_btn = QPushButton('取消')
                
                ok_btn.clicked.connect(self.accept)
                cancel_btn.clicked.connect(self.reject)
                
                button_layout.addWidget(ok_btn)
                button_layout.addWidget(cancel_btn)
                button_layout.addStretch()
                
                layout.addLayout(button_layout)
        
        dlg = AddItemDialog(self)
        if dlg.exec() == QDialog.Accepted:
            content = dlg.content_edit.toPlainText()
            if content:
                # 按换行符分割文本，添加多个项目
                items = content.strip().split('\n')
                for item in items:
                    item = item.strip()
                    if item:  # 忽略空行
                        is_completed = (dlg.status_combo.currentText() == '已完成')
                        priority = dlg.priority_combo.currentText()
                        due_date = dlg.date_edit.date().toString('yyyy-MM-dd') if dlg.date_edit.date().isValid() else ''
                        category = dlg.category_edit.text().strip() or '未分类'
                        
                        self.checklist_data.append({
                            'content': item,
                            'completed': is_completed,
                            'priority': priority,
                            'due_date': due_date,
                            'category': category
                        })
                self.is_modified = True  # 添加项目后设置为已修改状态
                self.populate_table()
                self.update_window_title()
                self.update_statistics()
                
    def on_remove_item(self):
        # 获取选中的行
        selected_rows = sorted(set(index.row() for index in self.table.selectedIndexes()), reverse=True)
        
        if not selected_rows:
            # 操作失败，使用消息框但取消提示音
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Warning)
            msg_box.setWindowTitle('警告')
            msg_box.setText('请先选择要删除的项目')
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
            msg_box.exec()
            return
        
        # 添加删除确认提示
        reply = QMessageBox.question(
            self, '确认删除', f'确定要删除选中的 {len(selected_rows)} 个项目吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # 删除选中的项目
        for row in selected_rows:
            if row < len(self.checklist_data):
                del self.checklist_data[row]
        
        # 更新表格
        self.is_modified = True  # 删除项目后设置为已修改状态
        self.populate_table()
        self.update_window_title()
        # 操作成功，在状态栏显示
        self.show_status_message(f'成功删除 {len(selected_rows)} 个选中项目')
        self.update_statistics()
        
    def on_select_all(self):
        """全选功能"""
        self.table.selectAll()
        
    def on_deselect_all(self):
        """全不选功能"""
        self.table.clearSelection()
        
    def on_invert_selection(self):
        """反选功能"""
        for row in range(self.table.rowCount()):
            is_selected = self.table.isRowSelected(row)
            if is_selected:
                self.table.selectRow(row)
                self.table.selectRow(-1)  # 取消选择
            else:
                self.table.selectRow(row)
                
    def mark_selected(self, completed):
        """将选中的项目标记为完成或未完成"""
        selected_rows = sorted(set(index.row() for index in self.table.selectedIndexes()))
        
        if not selected_rows:
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Warning)
            msg_box.setWindowTitle('警告')
            msg_box.setText('请先选择要标记的项目')
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
            msg_box.exec()
            return
        
        # 临时断开信号连接
        self.table.itemChanged.disconnect(self.on_item_changed)
        
        # 标记选中的项目
        for row in selected_rows:
            if row < self.table.rowCount():
                completed_item = self.table.item(row, 1)
                if completed:
                    completed_item.setCheckState(Qt.Checked)
                else:
                    completed_item.setCheckState(Qt.Unchecked)
                
                # 同时更新数据
                if row < len(self.checklist_data):
                    self.checklist_data[row]['completed'] = completed
        
        # 重新连接信号
        self.table.itemChanged.connect(self.on_item_changed)
        
        # 设置修改标志
        self.is_modified = True
        self.update_window_title()
        self.update_statistics()
        
        status = '已完成' if completed else '未完成'
        self.show_status_message(f'成功将 {len(selected_rows)} 个项目标记为{status}')
        
    def on_save(self):
        # 如果已有文件名，则直接保存
        if self.filename:
            self._save_to_file(self.filename)
        else:
            # 否则调用另存为功能
            self.on_save_as()
        
    def on_save_as(self):
        # 打开文件对话框让用户选择保存位置
        file_path, _ = QFileDialog.getSaveFileName(
            self, '保存清单文件', '', 'JSON文件 (*.json);;所有文件 (*)'
        )
        
        if file_path:
            # 确保文件有.json扩展名
            if not file_path.lower().endswith('.json'):
                file_path += '.json'
            
            self.filename = file_path
            self._save_to_file(file_path)
            # 更新窗口标题
            self.update_window_title()
            
            # 添加到最近文件列表
            if file_path in self.recent_files:
                self.recent_files.remove(file_path)
            self.recent_files.insert(0, file_path)
            self.update_recent_menu()
            
    def _save_to_file(self, file_path):
        # 从表格更新数据
        for row in range(self.table.rowCount()):
            if row < len(self.checklist_data):
                completed_item = self.table.item(row, 1)
                self.checklist_data[row]['completed'] = (completed_item.checkState() == Qt.Checked)
                
                # 同步其他字段
                content_item = self.table.item(row, 0)
                priority_item = self.table.item(row, 2)
                date_item = self.table.item(row, 3)
                category_item = self.table.item(row, 4)
                
                self.checklist_data[row]['content'] = content_item.text()
                self.checklist_data[row]['priority'] = priority_item.text()
                self.checklist_data[row]['due_date'] = date_item.text()
                self.checklist_data[row]['category'] = category_item.text()
        
        # 创建备份文件
        self._create_backup(file_path)
        
        # 保存到文件
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.checklist_data, f, ensure_ascii=False, indent=2)
            
            self.is_modified = False  # 保存成功后设置为未修改状态
            # 操作成功，在状态栏显示
            self.show_status_message(f'清单已保存到: {os.path.basename(file_path)}')
        except Exception as e:
            # 操作失败，使用消息框但取消提示音
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Critical)
            msg_box.setWindowTitle('错误')
            msg_box.setText(f'保存失败: {str(e)}')
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
            msg_box.exec()
            
    def _create_backup(self, file_path):
        """创建备份文件"""
        try:
            # 检查原文件是否存在
            if os.path.exists(file_path):
                # 创建备份文件路径 (添加.bak后缀)
                backup_path = f'{file_path}.bak'
                # 读取原文件内容
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 写入备份文件
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(content)
        except Exception as e:
            # 备份失败不影响主功能
            print(f'创建备份失败: {str(e)}')
            
    def export_data(self, format_type):
        """导出数据功能"""
        if format_type == 'csv':
            file_path, _ = QFileDialog.getSaveFileName(
                self, '导出为CSV', '', 'CSV文件 (*.csv);;所有文件 (*)'
            )
            
            if file_path:
                # 确保文件有.csv扩展名
                if not file_path.lower().endswith('.csv'):
                    file_path += '.csv'
                
                try:
                    import csv
                    with open(file_path, 'w', encoding='utf-8', newline='') as f:
                        writer = csv.writer(f)
                        # 写入标题行
                        writer.writerow(['项目内容', '完成状态', '优先级', '截止日期', '分类'])
                        # 写入数据行
                        for item in self.checklist_data:
                            completed_text = '是' if item.get('completed', False) else '否'
                            writer.writerow([
                                item.get('content', ''),
                                completed_text,
                                item.get('priority', '中'),
                                item.get('due_date', ''),
                                item.get('category', '未分类')
                            ])
                    self.show_status_message(f'数据已成功导出到: {os.path.basename(file_path)}')
                except Exception as e:
                    msg_box = QMessageBox(self)
                    msg_box.setIcon(QMessageBox.Critical)
                    msg_box.setWindowTitle('错误')
                    msg_box.setText(f'导出失败: {str(e)}')
                    msg_box.setStandardButtons(QMessageBox.Ok)
                    msg_box.setWindowFlags(msg_box.windowFlags() | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
                    msg_box.exec()

    def closeEvent(self, event):
        # 窗口关闭时提示用户保存，只有在有未保存修改时才提示
        if self.is_modified:
            reply = QMessageBox.question(
                self, '提示', '当前清单有未保存的修改，是否保存？',
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel, QMessageBox.Cancel
            )
            
            if reply == QMessageBox.Cancel:
                event.ignore()
            elif reply == QMessageBox.Yes:
                self.on_save()
                event.accept()
            else:
                event.accept()
        else:
            # 如果没有未保存的修改，直接接受关闭事件
            event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ChecklistApp()
    sys.exit(app.exec())