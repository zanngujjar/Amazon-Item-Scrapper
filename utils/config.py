"""
Configuration Settings for Amazon Web Scraper
"""

import os
import json
from typing import Dict, Any, Optional
from pathlib import Path


class Config:
    def __init__(self):
        self.config_dir = Path.home() / ".amazon_scraper"
        self.config_file = self.config_dir / "config.json"
        self.default_config = self._get_default_config()
        self.config = self._load_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration settings"""
        return {
            "scraping": {
                "delay_min": 1,
                "delay_max": 3,
                "timeout": 15,
                "retry_attempts": 3,
                "respect_robots_txt": True,
                "max_concurrent_requests": 1
            },
            "browser": {
                "default_url": "https://www.amazon.com",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "enable_javascript": True,
                "cache_enabled": True
            },
            "export": {
                "default_format": "xlsx",
                "include_timestamp": True,
                "auto_adjust_columns": True,
                "create_tables": True,
                "max_cell_length": 1000
            },
            "ui": {
                "theme": "default",
                "window_size": "1400x800",
                "remember_window_state": True,
                "auto_save_tables": False,
                "confirm_deletes": True
            },
            "data": {
                "max_rows_per_table": 10000,
                "auto_dedupe_urls": True,
                "data_validation": True,
                "backup_enabled": True,
                "backup_interval": 30  # minutes
            },
            "logging": {
                "level": "INFO",
                "file_enabled": True,
                "console_enabled": True,
                "max_file_size": 10,  # MB
                "backup_count": 5
            }
        }

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if not self.config_file.exists():
            return self._create_default_config()

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # Merge with defaults to ensure all keys exist
            return self._merge_configs(self.default_config, config)

        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading config: {e}. Using defaults.")
            return self.default_config.copy()

    def _create_default_config(self) -> Dict[str, Any]:
        """Create default configuration file"""
        self.config_dir.mkdir(exist_ok=True)

        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.default_config, f, indent=4)
        except IOError as e:
            print(f"Warning: Could not create config file: {e}")

        return self.default_config.copy()

    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        """Recursively merge user config with defaults"""
        merged = default.copy()

        for key, value in user.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value

        return merged

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'scraping.delay_min')"""
        keys = key.split('.')
        current = self.config

        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default

        return current

    def set(self, key: str, value: Any) -> bool:
        """Set configuration value using dot notation"""
        keys = key.split('.')
        current = self.config

        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        # Set the value
        current[keys[-1]] = value
        return self.save()

    def save(self) -> bool:
        """Save current configuration to file"""
        try:
            self.config_dir.mkdir(exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False

    def reset(self) -> bool:
        """Reset configuration to defaults"""
        self.config = self.default_config.copy()
        return self.save()

    def get_scraping_config(self) -> Dict[str, Any]:
        """Get scraping-specific configuration"""
        return self.config.get('scraping', {})

    def get_browser_config(self) -> Dict[str, Any]:
        """Get browser-specific configuration"""
        return self.config.get('browser', {})

    def get_export_config(self) -> Dict[str, Any]:
        """Get export-specific configuration"""
        return self.config.get('export', {})

    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI-specific configuration"""
        return self.config.get('ui', {})

    def get_data_config(self) -> Dict[str, Any]:
        """Get data management configuration"""
        return self.config.get('data', {})

    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self.config.get('logging', {})

    def update_scraping_config(self, **kwargs) -> bool:
        """Update scraping configuration"""
        for key, value in kwargs.items():
            self.config['scraping'][key] = value
        return self.save()

    def update_browser_config(self, **kwargs) -> bool:
        """Update browser configuration"""
        for key, value in kwargs.items():
            self.config['browser'][key] = value
        return self.save()

    def update_export_config(self, **kwargs) -> bool:
        """Update export configuration"""
        for key, value in kwargs.items():
            self.config['export'][key] = value
        return self.save()

    def update_ui_config(self, **kwargs) -> bool:
        """Update UI configuration"""
        for key, value in kwargs.items():
            self.config['ui'][key] = value
        return self.save()

    def get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for requests"""
        return {
            'User-Agent': self.get('browser.user_agent'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

    def is_valid(self) -> bool:
        """Validate current configuration"""
        required_keys = [
            'scraping.delay_min',
            'scraping.delay_max',
            'scraping.timeout',
            'browser.default_url',
            'browser.user_agent'
        ]

        for key in required_keys:
            if self.get(key) is None:
                return False

        # Validate ranges
        if self.get('scraping.delay_min', 0) >= self.get('scraping.delay_max', 1):
            return False

        if self.get('scraping.timeout', 0) <= 0:
            return False

        return True

    def get_config_summary(self) -> str:
        """Get a summary of current configuration"""
        summary = []
        summary.append("=== Amazon Scraper Configuration ===")
        summary.append(f"Config file: {self.config_file}")
        summary.append("")

        summary.append("Scraping Settings:")
        scraping = self.get_scraping_config()
        for key, value in scraping.items():
            summary.append(f"  {key}: {value}")

        summary.append("")
        summary.append("Browser Settings:")
        browser = self.get_browser_config()
        for key, value in browser.items():
            if key == 'user_agent':
                summary.append(f"  {key}: {value[:50]}...")
            else:
                summary.append(f"  {key}: {value}")

        summary.append("")
        summary.append("Export Settings:")
        export = self.get_export_config()
        for key, value in export.items():
            summary.append(f"  {key}: {value}")

        return "\n".join(summary)


# Global configuration instance
config = Config()