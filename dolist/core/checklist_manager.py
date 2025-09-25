class ChecklistManager:
    def __init__(self):
        self.checklist_data = []
        self.is_modified = False
        self.filename = None
        
    def load_default_data(self):
        """加载默认示例数据"""
        self.checklist_data = [
            {'content': '示例任务1', 'completed': False, 'priority': '中', 'due_date': '', 'category': '未分类'},
            {'content': '示例任务2', 'completed': True, 'priority': '高', 'due_date': '', 'category': '未分类'}
        ]
        self.is_modified = False
        
    def add_item(self, content, completed=False, priority='中', due_date='', category='未分类'):
        """添加新的清单项目"""
        self.checklist_data.append({
            'content': content,
            'completed': completed,
            'priority': priority,
            'due_date': due_date,
            'category': category
        })
        self.is_modified = True
        
    def remove_items(self, indices):
        """删除指定索引的项目"""
        # 按索引从大到小排序，避免删除时索引变化
        for index in sorted(indices, reverse=True):
            if 0 <= index < len(self.checklist_data):
                del self.checklist_data[index]
        if indices:
            self.is_modified = True
            
    def update_item(self, index, field, value):
        """更新指定项目的字段"""
        if 0 <= index < len(self.checklist_data) and field in self.checklist_data[index]:
            self.checklist_data[index][field] = value
            self.is_modified = True
            
    def mark_completed(self, indices, completed=True):
        """将指定索引的项目标记为完成或未完成"""
        for index in indices:
            if 0 <= index < len(self.checklist_data):
                self.checklist_data[index]['completed'] = completed
        if indices:
            self.is_modified = True
            
    def get_statistics(self):
        """获取统计信息"""
        total = len(self.checklist_data)
        completed = sum(1 for item in self.checklist_data if item.get('completed', False))
        
        if total > 0:
            completion_rate = (completed / total) * 100
            return {
                'total': total,
                'completed': completed,
                'completion_rate': completion_rate
            }
        else:
            return {
                'total': 0,
                'completed': 0,
                'completion_rate': 0
            }
            
    def search_items(self, keyword):
        """搜索项目"""
        if not keyword:
            return self.checklist_data.copy()
            
        keyword = keyword.lower()
        filtered_data = []
        for item in self.checklist_data:
            if (keyword in item.get('content', '').lower() or 
                keyword in item.get('category', '').lower()):
                filtered_data.append(item)
        
        return filtered_data