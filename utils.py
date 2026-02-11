"""
Utility Functions
"""

import os
import sys
import tempfile

class Utils:
    """Utility functions used across modules"""
    
    @staticmethod
    def get_temp_dir():
        """Get temporary directory path"""
        if sys.platform == 'win32':
            return os.environ.get('TEMP', tempfile.gettempdir())
        else:
            return tempfile.gettempdir()
    
    @staticmethod
    def get_home_dir():
        """Get user home directory"""
        return os.path.expanduser('~')
    
    @staticmethod
    def format_size(size_bytes):
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} PB"
    
    @staticmethod
    def safe_decode(data, encodings=['utf-8', 'latin-1', 'cp1252']):
        """Try multiple encodings to decode bytes"""
        if isinstance(data, str):
            return data
        
        for encoding in encodings:
            try:
                return data.decode(encoding)
            except:
                continue
        
        return data.decode('utf-8', errors='ignore')
    
    @staticmethod
    def is_admin():
        """Check if running with admin/root privileges"""
        try:
            if sys.platform == 'win32':
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin()
            else:
                return os.geteuid() == 0
        except:
            return False