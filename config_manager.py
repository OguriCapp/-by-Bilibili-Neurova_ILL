"""
方案管理模块
负责方案的保存、加载和列表管理
"""

import json
import sys
from pathlib import Path

class ConfigManager:
    def __init__(self):
        # 获取程序目录
        if getattr(sys, 'frozen', False):
            # 打包后的exe：使用exe所在目录（用户目录）
            # 注意：我们故意不使用 _MEIPASS，因为我们需要方案文件持久化保存
            self.base_dir = Path(sys.executable).parent
        else:
            # 开发模式
            self.base_dir = Path(__file__).parent
        
        # 方案存储目录 (如果不存在会自动创建)
        # 这符合用户需求：在exe同级目录下自动生成 schemes 文件夹
        self.schemes_dir = self.base_dir / "schemes"
        self.schemes_dir.mkdir(exist_ok=True)
        
    def save_scheme(self, name, scheme_data):
        """
        保存方案
        
        Args:
            name: 方案名称
            scheme_data: 方案数据字典
            
        Returns:
            bool: 是否保存成功
        """
        try:
            # 确保方案名称安全（移除非法字符）
            safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
            if not safe_name:
                return False
            
            file_path = self.schemes_dir / f"{safe_name}.json"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(scheme_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存方案失败: {e}")
            return False
    
    def load_scheme(self, name):
        """
        加载方案
        
        Args:
            name: 方案名称（不含.json扩展名）
            
        Returns:
            dict: 方案数据，失败返回None
        """
        try:
            # 如果name包含扩展名，移除它
            if name.endswith('.json'):
                name = name[:-5]
            
            file_path = self.schemes_dir / f"{name}.json"
            
            if not file_path.exists():
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                scheme_data = json.load(f)
            
            return scheme_data
        except Exception as e:
            print(f"加载方案失败: {e}")
            return None
    
    def list_schemes(self):
        """
        列出所有已保存的方案
        
        Returns:
            list: 方案名称列表
        """
        schemes = []
        try:
            for file_path in self.schemes_dir.glob("*.json"):
                schemes.append(file_path.stem)  # 不含扩展名的文件名
        except Exception as e:
            print(f"列出方案失败: {e}")
        
        return sorted(schemes)
    
    def delete_scheme(self, name):
        """
        删除方案
        
        Args:
            name: 方案名称
            
        Returns:
            bool: 是否删除成功
        """
        try:
            if name.endswith('.json'):
                name = name[:-5]
            
            file_path = self.schemes_dir / f"{name}.json"
            
            if file_path.exists():
                file_path.unlink()
                return True
            
            return False
        except Exception as e:
            print(f"删除方案失败: {e}")
            return False
