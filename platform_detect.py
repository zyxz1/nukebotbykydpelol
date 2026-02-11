"""
Platform Detection Module
Detects OS and available features
"""

import sys
import os
import platform
import subprocess

class PlatformInfo:
    """Detect and store platform information"""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.is_windows = self.system == 'windows'
        self.is_linux = self.system == 'linux'
        self.is_termux = self._detect_termux()
        self.is_android = self.is_termux
        self.architecture = platform.machine()
        self.python_version = sys.version
        
        # Feature availability
        self.features = self._detect_features()
    
    def _detect_termux(self):
        """Check if running in Termux"""
        # Check for Termux-specific paths
        termux_indicators = [
            os.path.exists('/data/data/com.termux'),
            'TERMUX_VERSION' in os.environ,
            os.path.exists(os.path.expanduser('~/../usr')),
            'com.termux' in os.environ.get('PREFIX', '')
        ]
        return any(termux_indicators)
    
    def _detect_features(self):
        """Detect available features on this platform"""
        features = {
            'screenshot': False,
            'webcam': False,
            'keylogger': False,
            'microphone': False,
            'clipboard': False,
            'browser_passwords': False,
            'wifi_passwords': False,
            'persistence': False,
            'gui_control': False,
            'termux_api': False,
        }
        
        if self.is_windows:
            features['screenshot'] = self._check_import('PIL.ImageGrab')
            features['webcam'] = self._check_import('cv2')
            features['keylogger'] = self._check_import('pynput')
            features['microphone'] = self._check_import('sounddevice')
            features['clipboard'] = self._check_import('win32clipboard')
            features['browser_passwords'] = self._check_import('win32crypt')
            features['wifi_passwords'] = True
            features['persistence'] = True
            features['gui_control'] = self._check_import('pyautogui')
        
        elif self.is_termux:
            features['screenshot'] = self._check_termux_api('termux-screenshot')
            features['webcam'] = self._check_termux_api('termux-camera-photo')
            features['microphone'] = self._check_termux_api('termux-microphone-record')
            features['clipboard'] = self._check_termux_api('termux-clipboard-get')
            features['termux_api'] = self._check_command('termux-info')
            features['wifi_passwords'] = False  # Requires root
            features['persistence'] = True
            
        elif self.is_linux:
            features['screenshot'] = self._check_command('scrot') or self._check_import('PIL.ImageGrab')
            features['webcam'] = self._check_import('cv2')
            features['keylogger'] = self._check_import('pynput')
            features['clipboard'] = self._check_command('xclip')
            features['persistence'] = True
        
        return features
    
    def _check_import(self, module):
        """Check if a module can be imported"""
        try:
            __import__(module.split('.')[0])
            return True
        except ImportError:
            return False
    
    def _check_command(self, cmd):
        """Check if a command exists"""
        try:
            subprocess.run(['which', cmd], capture_output=True, check=True)
            return True
        except:
            return False
    
    def _check_termux_api(self, cmd):
        """Check if Termux API command exists"""
        try:
            result = subprocess.run(['which', cmd], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def get_summary(self):
        """Get platform summary string"""
        if self.is_termux:
            platform_name = "Termux (Android)"
        elif self.is_windows:
            platform_name = f"Windows {platform.release()}"
        elif self.is_linux:
            platform_name = f"Linux ({platform.release()})"
        else:
            platform_name = self.system
        
        return {
            'platform': platform_name,
            'architecture': self.architecture,
            'features': self.features
        }

# Global instance
PLATFORM = PlatformInfo()