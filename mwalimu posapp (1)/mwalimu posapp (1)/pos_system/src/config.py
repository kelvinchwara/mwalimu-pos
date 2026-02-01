import os
import json
from pathlib import Path

class Config:
    def __init__(self):
        self.app_name = "SmartPOS"
        self.version = "1.0.0"
        self.db_name = "pos_database.db"
        self.backup_dir = "backups"
        self.receipt_dir = "receipts"
        
        # Dark theme colors
        self.colors = {
            'bg_primary': '#1a1a1a',
            'bg_secondary': '#2d2d2d',
            'bg_tertiary': '#3a3a3a',
            'text_primary': '#ffffff',
            'text_secondary': '#b0b0b0',
            'accent': '#007acc',
            'success': '#28a745',
            'warning': '#ffc107',
            'danger': '#dc3545',
            'info': '#17a2b8'
        }
        
        # Window settings
        self.window_size = "1200x700"
        self.min_window_size = "1000x600"
        
    def get_db_path(self):
        """Get database path"""
        return os.path.join(self.get_app_data_dir(), self.db_name)
    
    def get_app_data_dir(self):
        """Get application data directory"""
        if os.name == 'nt':  # Windows
            app_data = os.environ.get('APPDATA', '')
            return os.path.join(app_data, self.app_name)
        else:
            home = os.path.expanduser('~')
            return os.path.join(home, f'.{self.app_name.lower()}')
    
    def get_backup_dir(self):
        """Get backup directory path"""
        return os.path.join(self.get_app_data_dir(), self.backup_dir)
    
    def get_receipt_dir(self):
        """Get receipts directory path"""
        return os.path.join(self.get_app_data_dir(), self.receipt_dir)
    
    def ensure_directories(self):
        """Create necessary directories"""
        dirs = [
            self.get_app_data_dir(),
            self.get_backup_dir(),
            self.get_receipt_dir()
        ]
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def save_settings(self, settings_dict):
        """Save application settings"""
        settings_file = os.path.join(self.get_app_data_dir(), 'settings.json')
        with open(settings_file, 'w') as f:
            json.dump(settings_dict, f, indent=4)
    
    def load_settings(self):
        """Load application settings"""
        settings_file = os.path.join(self.get_app_data_dir(), 'settings.json')
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}