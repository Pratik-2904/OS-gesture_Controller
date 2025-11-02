"""
Windows-specific action implementations.
Uses PyAutoGUI and win32 APIs.
"""

import pyautogui
from .base_action import BaseAction
from utils.logger import get_logger

logger = get_logger()

# Try to import Windows-specific modules
try:
    import win32gui
    import win32con
    WINDOWS_API_AVAILABLE = True
except ImportError:
    WINDOWS_API_AVAILABLE = False
    logger.warning("win32gui not available. Some Windows-specific features will be limited.")


class WindowsActions(BaseAction):
    """Windows-specific action implementations."""
    
    def __init__(self):
        """Initialize Windows action handler."""
        super().__init__()
        
        # Configure PyAutoGUI for Windows
        pyautogui.PAUSE = 0.1
        pyautogui.FAILSAFE = True
    
    def _get_platform(self) -> str:
        """Get platform name."""
        return "Windows"
    
    def _get_active_window(self):
        """Get the active window handle."""
        if not WINDOWS_API_AVAILABLE:
            return None
        
        try:
            return win32gui.GetForegroundWindow()
        except Exception as e:
            logger.error(f"Error getting active window: {e}")
            return None
    
    def minimize_window(self) -> bool:
        """Minimize the active window."""
        if WINDOWS_API_AVAILABLE:
            try:
                hwnd = self._get_active_window()
                if hwnd:
                    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                    return True
            except Exception as e:
                logger.error(f"Error minimizing window with win32: {e}")
        
        # Fallback to keyboard shortcut
        try:
            pyautogui.hotkey('win', 'down')
            return True
        except Exception as e:
            logger.error(f"Error minimizing window: {e}")
            return False
    
    def maximize_window(self) -> bool:
        """Maximize the active window."""
        if WINDOWS_API_AVAILABLE:
            try:
                hwnd = self._get_active_window()
                if hwnd:
                    win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                    return True
            except Exception as e:
                logger.error(f"Error maximizing window with win32: {e}")
        
        # Fallback to keyboard shortcut
        try:
            pyautogui.hotkey('win', 'up')
            return True
        except Exception as e:
            logger.error(f"Error maximizing window: {e}")
            return False
    
    def restore_window(self) -> bool:
        """Restore window to normal size."""
        if WINDOWS_API_AVAILABLE:
            try:
                hwnd = self._get_active_window()
                if hwnd:
                    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                    return True
            except Exception as e:
                logger.error(f"Error restoring window with win32: {e}")
        
        # Fallback to keyboard shortcut (Win+Down twice)
        try:
            pyautogui.hotkey('win', 'down')
            return True
        except Exception as e:
            logger.error(f"Error restoring window: {e}")
            return False
    
    def switch_tab_next(self) -> bool:
        """Switch to next tab using Ctrl+Tab."""
        try:
            pyautogui.hotkey('ctrl', 'tab')
            return True
        except Exception as e:
            logger.error(f"Error switching tab: {e}")
            return False
    
    def switch_tab_prev(self) -> bool:
        """Switch to previous tab using Ctrl+Shift+Tab."""
        try:
            pyautogui.hotkey('ctrl', 'shift', 'tab')
            return True
        except Exception as e:
            logger.error(f"Error switching tab: {e}")
            return False
    
    def switch_desktop_left(self) -> bool:
        """Switch to left virtual desktop using Win+Ctrl+Left."""
        try:
            pyautogui.hotkey('win', 'ctrl', 'left')
            return True
        except Exception as e:
            logger.error(f"Error switching desktop: {e}")
            return False
    
    def switch_desktop_right(self) -> bool:
        """Switch to right virtual desktop using Win+Ctrl+Right."""
        try:
            pyautogui.hotkey('win', 'ctrl', 'right')
            return True
        except Exception as e:
            logger.error(f"Error switching desktop: {e}")
            return False
    
    def mission_control(self) -> bool:
        """Show Task View using Win+Tab."""
        try:
            pyautogui.hotkey('win', 'tab')
            return True
        except Exception as e:
            logger.error(f"Error showing task view: {e}")
            return False
    
    def show_desktop(self) -> bool:
        """Show desktop using Win+D."""
        try:
            pyautogui.hotkey('win', 'd')
            return True
        except Exception as e:
            logger.error(f"Error showing desktop: {e}")
            return False
    
    def close_window(self) -> bool:
        """Close the active window using Alt+F4."""
        try:
            pyautogui.hotkey('alt', 'f4')
            return True
        except Exception as e:
            logger.error(f"Error closing window: {e}")
            return False
    
    def switch_application(self) -> bool:
        """Switch between applications using Alt+Tab."""
        try:
            pyautogui.hotkey('alt', 'tab')
            return True
        except Exception as e:
            logger.error(f"Error switching application: {e}")
            return False


def test_windows_actions():
    """Test Windows actions."""
    import time
    
    logger.info("Testing Windows actions...")
    logger.info("NOTE: This test will control your system. Close important apps first.")
    logger.info("Test will start in 3 seconds...")
    time.sleep(3)
    
    actions = WindowsActions()
    
    # Test supported actions
    print("\nSupported actions:")
    for action in actions.get_supported_actions():
        print(f"  - {action}")
    
    # Test specific actions (commented out to prevent accidental execution)
    # Uncomment to test individual actions
    
    # logger.info("Testing Task View...")
    # actions.mission_control()
    # time.sleep(2)
    
    # logger.info("Testing desktop switch...")
    # actions.switch_desktop_right()
    # time.sleep(1)
    # actions.switch_desktop_left()
    
    logger.info("Test completed (most tests commented out for safety)")


if __name__ == "__main__":
    test_windows_actions()
