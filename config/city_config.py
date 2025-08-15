#!/usr/bin/env python3
"""
城市配置管理器
统一管理Boss直聘支持的城市信息
"""

import os
import yaml
import logging
from typing import Dict, List, Optional, Union
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CityInfo:
    """城市信息数据类"""
    key: str           # 英文标识，如 'shanghai'
    name: str          # 中文名称，如 '上海'
    code: str          # Boss直聘城市代码，如 '101020100'
    keywords: List[str] # 搜索关键词，如 ['上海', 'sh', 'shanghai']


class CityConfigManager:
    """城市配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化城市配置管理器
        
        Args:
            config_path: 配置文件路径，默认使用同目录下的cities.yaml
        """
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_path = config_path or os.path.join(base_dir, 'cities.yaml')
        self._cities: Dict[str, CityInfo] = {}
        self._city_names: Dict[str, str] = {}  # 中文名到英文key的映射
        self._default_city = "shanghai"
        self._load_config()
    
    def _load_config(self) -> None:
        """加载城市配置文件"""
        try:
            if not os.path.exists(self.config_path):
                logger.error(f"城市配置文件不存在: {self.config_path}")
                self._load_fallback_config()
                return
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            if not config or 'cities' not in config:
                logger.error("城市配置文件格式错误")
                self._load_fallback_config()
                return
            
            # 加载城市信息
            for city_key, city_data in config['cities'].items():
                city_info = CityInfo(
                    key=city_key,
                    name=city_data.get('name', city_key),
                    code=city_data.get('code', '101020100'),  # 默认上海代码
                    keywords=city_data.get('keywords', [city_key])
                )
                self._cities[city_key] = city_info
                self._city_names[city_info.name] = city_key
            
            # 加载默认配置
            default_config = config.get('default', {})
            self._default_city = default_config.get('city', 'shanghai')
            
            logger.info(f"✅ 成功加载 {len(self._cities)} 个城市配置")
            
        except Exception as e:
            logger.error(f"加载城市配置失败: {e}")
            self._load_fallback_config()
    
    def _load_fallback_config(self) -> None:
        """加载备用配置（硬编码的基础城市）"""
        logger.info("使用备用城市配置")
        fallback_cities = {
            "shanghai": {"name": "上海", "code": "101020100", "keywords": ["上海", "sh", "shanghai"]},
            "beijing": {"name": "北京", "code": "101010100", "keywords": ["北京", "bj", "beijing"]},
            "shenzhen": {"name": "深圳", "code": "101280600", "keywords": ["深圳", "sz", "shenzhen"]},
            "hangzhou": {"name": "杭州", "code": "101210100", "keywords": ["杭州", "hz", "hangzhou"]}
        }
        
        for city_key, city_data in fallback_cities.items():
            city_info = CityInfo(
                key=city_key,
                name=city_data['name'],
                code=city_data['code'],
                keywords=city_data['keywords']
            )
            self._cities[city_key] = city_info
            self._city_names[city_info.name] = city_key
    
    def get_city_info(self, city_identifier: str) -> Optional[CityInfo]:
        """根据城市标识获取城市信息
        
        Args:
            city_identifier: 城市标识（可以是英文key、中文名或关键词）
            
        Returns:
            城市信息对象，未找到返回None
        """
        city_identifier = city_identifier.strip().lower()
        
        # 直接匹配英文key
        if city_identifier in self._cities:
            return self._cities[city_identifier]
        
        # 匹配中文名
        for city_info in self._cities.values():
            if city_info.name == city_identifier:
                return city_info
        
        # 模糊匹配关键词
        for city_info in self._cities.values():
            if any(keyword.lower() in city_identifier for keyword in city_info.keywords):
                return city_info
        
        return None
    
    def normalize_city(self, city: Union[str, int]) -> str:
        """标准化城市名称为英文key
        
        Args:
            city: 城市标识
            
        Returns:
            标准化的英文城市key
        """
        city_str = str(city).strip()
        city_info = self.get_city_info(city_str)
        
        if city_info:
            return city_info.key
        
        # 未找到时返回默认城市
        logger.warning(f"未识别的城市: {city}，使用默认城市{self._default_city}")
        return self._default_city
    
    def get_city_code(self, city_identifier: str) -> str:
        """获取城市的Boss直聘代码
        
        Args:
            city_identifier: 城市标识
            
        Returns:
            Boss直聘城市代码
        """
        city_info = self.get_city_info(city_identifier)
        if city_info:
            return city_info.code
        
        # 返回默认城市代码
        default_city_info = self._cities.get(self._default_city)
        return default_city_info.code if default_city_info else "101020100"
    
    def get_city_name(self, city_identifier: str) -> str:
        """获取城市中文名称
        
        Args:
            city_identifier: 城市标识
            
        Returns:
            城市中文名称
        """
        city_info = self.get_city_info(city_identifier)
        if city_info:
            return city_info.name
        
        return "未知城市"
    
    def get_all_cities(self) -> List[CityInfo]:
        """获取所有城市信息列表
        
        Returns:
            城市信息列表
        """
        return list(self._cities.values())
    
    def get_cities_for_selection(self) -> List[Dict[str, str]]:
        """获取用于选择界面的城市列表
        
        Returns:
            包含key, name的字典列表
        """
        return [
            {"key": city_info.key, "name": city_info.name}
            for city_info in self._cities.values()
        ]
    
    def get_city_mapping(self) -> Dict[str, Dict[str, str]]:
        """获取城市映射字典（兼容旧接口）
        
        Returns:
            城市映射字典
        """
        return {
            city_info.key: {
                "name": city_info.name,
                "code": city_info.code
            }
            for city_info in self._cities.values()
        }
    
    def reload_config(self) -> None:
        """重新加载配置文件"""
        self._cities.clear()
        self._city_names.clear()
        self._load_config()
    
    def get_supported_cities_count(self) -> int:
        """获取支持的城市数量"""
        return len(self._cities)


# 全局城市配置管理器实例
_city_config_manager = None


def get_city_config_manager() -> CityConfigManager:
    """获取全局城市配置管理器实例"""
    global _city_config_manager
    if _city_config_manager is None:
        _city_config_manager = CityConfigManager()
    return _city_config_manager


# 便捷函数
def get_city_info(city_identifier: str) -> Optional[CityInfo]:
    """便捷函数：获取城市信息"""
    return get_city_config_manager().get_city_info(city_identifier)


def normalize_city(city: Union[str, int]) -> str:
    """便捷函数：标准化城市名称"""
    return get_city_config_manager().normalize_city(city)


def get_city_code(city_identifier: str) -> str:
    """便捷函数：获取城市代码"""
    return get_city_config_manager().get_city_code(city_identifier)


def get_city_name(city_identifier: str) -> str:
    """便捷函数：获取城市中文名称"""
    return get_city_config_manager().get_city_name(city_identifier)


def get_all_cities() -> List[CityInfo]:
    """便捷函数：获取所有城市"""
    return get_city_config_manager().get_all_cities()


if __name__ == "__main__":
    # 测试代码
    manager = CityConfigManager()
    
    print("🏙️ 城市配置测试:")
    print(f"支持城市数量: {manager.get_supported_cities_count()}")
    
    test_cities = ["上海", "beijing", "广州", "济南", "石家庄", "不存在的城市"]
    for city in test_cities:
        info = manager.get_city_info(city)
        if info:
            print(f"✅ {city} -> {info.name}({info.key}) - {info.code}")
        else:
            normalized = manager.normalize_city(city)
            print(f"❌ {city} -> 未找到，使用默认: {normalized}")
