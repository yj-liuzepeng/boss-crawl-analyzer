import os
import yaml
from typing import Any, Dict, Optional


class ConfigManager:
    """Lightweight YAML-backed configuration manager.

    Loads `app_config.yaml` from the same directory by default and exposes
    a simple accessor `get_app_config(section, default)` used by existing crawlers.
    """

    def __init__(self, config_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_path = config_path or os.path.join(base_dir, 'app_config.yaml')
        self._config: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.config_path):
            self._config = {}
            return
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
        except Exception:
            # Fallback to empty config on parse errors
            self._config = {}

    def reload(self) -> None:
        self._load()

    def get_app_config(self, app_name: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        apps = self._config.get('apps', {})
        if not isinstance(apps, dict):
            return default or {}
        return apps.get(app_name, default or {})

    def get(self, *keys: str, default: Any = None) -> Any:
        node: Any = self._config
        for key in keys:
            if not isinstance(node, dict):
                return default
            node = node.get(key)
            if node is None:
                return default
        return node 