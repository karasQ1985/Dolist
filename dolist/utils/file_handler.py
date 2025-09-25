import json
import os
import csv
from tkinter import filedialog, messagebox

class FileHandler:
    def __init__(self, checklist_manager):
        self.checklist_manager = checklist_manager
        
    def open_file(self):
        """打开文件对话框并加载JSON文件"""
        # 提示用户是否保存当前文件
        if self.checklist_manager.is_modified:
            reply = messagebox.askyesnocancel("提示", "当前清单有未保存的修改，是否保存？")
            if reply is None:  # Cancel
                return False
            elif reply:  # Yes
                if not self.save():
                    return False
        
        # 打开文件对话框
        file_path = filedialog.askopenfilename(
            title="打开清单文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.checklist_manager.checklist_data = json.load(f)
                self.checklist_manager.filename = file_path
                self.checklist_manager.is_modified = False
                return True
            except Exception as e:
                messagebox.showerror("错误", f"打开文件失败: {str(e)}")
                return False
        
        return False
        
    def save(self):
        """保存当前文件"""
        if self.checklist_manager.filename:
            return self._save_to_file(self.checklist_manager.filename)
        else:
            return self.save_as()
            
    def save_as(self):
        """另存为对话框"""
        file_path = filedialog.asksaveasfilename(
            title="保存清单文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*")]
        )
        
        if file_path:
            # 确保文件有.json扩展名
            if not file_path.lower().endswith('.json'):
                file_path += '.json'
            
            self.checklist_manager.filename = file_path
            return self._save_to_file(file_path)
        
        return False
        
    def _save_to_file(self, file_path):
        """保存数据到文件"""
        try:
            # 创建备份文件
            self._create_backup(file_path)
            
            # 保存到文件
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(
                    self.checklist_manager.checklist_data, 
                    f, 
                    ensure_ascii=False, 
                    indent=2
                )
            
            self.checklist_manager.is_modified = False
            return True
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
            return False
            
    def _create_backup(self, file_path):
        """创建备份文件"""
        try:
            if os.path.exists(file_path):
                backup_path = f"{file_path}.bak"
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(content)
        except Exception as e:
            # 备份失败不影响主功能
            print(f"创建备份失败: {str(e)}")
            
    def export_to_csv(self):
        """导出数据为CSV格式"""
        file_path = filedialog.asksaveasfilename(
            title="导出为CSV",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*")]
        )
        
        if file_path:
            # 确保文件有.csv扩展名
            if not file_path.lower().endswith('.csv'):
                file_path += '.csv'
            
            try:
                with open(file_path, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    # 写入标题行
                    writer.writerow(['项目内容', '完成状态', '优先级', '截止日期', '分类'])
                    # 写入数据行
                    for item in self.checklist_manager.checklist_data:
                        completed_text = '是' if item.get('completed', False) else '否'
                        writer.writerow([
                            item.get('content', ''),
                            completed_text,
                            item.get('priority', '中'),
                            item.get('due_date', ''),
                            item.get('category', '未分类')
                        ])
                return True
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
                return False
        
        return False