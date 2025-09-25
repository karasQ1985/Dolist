import json
import os

class ConfigManager:
    def __init__(self):
        self.config_file = os.path.join(os.path.expanduser("~"), ".dolist_config.json")
        self.config = self._load_config()
        
    def _load_config(self):
        """加载配置文件"""
        default_config = {
            "recent_files": [],
            "window_size": {"width": 900, "height": 600},
            "window_position": {"x": 100, "y": 100}
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # 合并默认配置和用户配置
                    for key, value in default_config.items():
                        if key not in user_config:
                            user_config[key] = value
                    return user_config
            except Exception:
                return default_config
        
        return default_config
        
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
            
    def get_recent_files(self):
        """获取最近打开的文件列表"""
        return self.config.get("recent_files", [])
        
    def add_recent_file(self, file_path):
        """添加文件到最近打开列表"""
        recent_files = self.config.get("recent_files", [])
        
        # 如果文件已存在于列表中，先移除
        if file_path in recent_files:
            recent_files.remove(file_path)
        
        # 添加到列表开头
        recent_files.insert(0, file_path)
        
        # 限制列表长度为10
        self.config["recent_files"] = recent_files[:10]
        
        # 保存配置
        self.save_config()
        
    def remove_recent_file(self, file_path):
        """从最近打开列表中移除文件"""
        recent_files = self.config.get("recent_files", [])
        if file_path in recent_files:
            recent_files.remove(file_path)
            self.config["recent_files"] = recent_files
            self.save_config()
            
    def get_window_size(self):
        """获取窗口大小配置"""
        return self.config.get("window_size", {"width": 900, "height": 600})
        
    def set_window_size(self, width, height):
        """设置窗口大小配置"""
        self.config["window_size"] = {"width": width, "height": height}
        self.save_config()
        
    def get_window_position(self):
        """获取窗口位置配置"""
        return self.config.get("window_position", {"x": 100, "y": 100})
        
    def set_window_position(self, x, y):
        """设置窗口位置配置"""
        self.config["window_position"] = {"x": x, "y": y}
        self.save_config()