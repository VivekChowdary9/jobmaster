"""
Configuration Management
"""

import json
import os
from typing import Any, Dict


class Config:
    def __init__(self, config_file: str = "jobmaster_config.json"):
        self.config_file = config_file
        self.default_config = {
            "max_retries": 3,
            "backoff_base": 2,
            "job_timeout": 300,
            "workers": 1
        }
        self._ensure_config_file()
    
    def _ensure_config_file(self):
        """Create config file with defaults if it doesn't exist"""
        if not os.path.exists(self.config_file):
            self._save_config(self.default_config)
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return self.default_config.copy()
    
    def _save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        config = self._load_config()
        return config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        config = self._load_config()
        config[key] = value
        self._save_config(config)
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values"""
        return self._load_config()