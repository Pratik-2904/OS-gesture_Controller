"""
macOS-specific action implementations.
Uses AppleScript, PyAutoGUI, and native macOS APIs.
"""

import subprocess
import pyautogui
from .base_action import BaseAction
from utils.logger import get_logger

logger = get_logger()


class MacActions(BaseAction):
    """macOS-specific action implementations."""
    
    def __init__(self):
        """Initialize macOS action handler."""
        super().__init__()
        
        # Configure PyAutoGUI for macOS
        pyautogui.PAUSE = 0.1
        pyautogui.FAILSAFE = True
    
    def _get_platform(self) -> str:
        """Get platform name."""
        return "macOS"
    
    def _run_applescript(self, script: str) -> bool:
        """
        Execute AppleScript command.
        
        Args:
            script: AppleScript code to execute
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                logger.error(f"AppleScript error: {result.stderr}")
                return False
            
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("AppleScript execution timed out")
            return False
        except Exception as e:
            logger.error(f"Error running AppleScript: {e}")
            return False
    
    def minimize_window(self) -> bool:
        """Minimize the active window using AppleScript."""
        script = '''
        tell application "System Events"
            tell (first process whose frontmost is true)
                set visible to false
            end tell
        end tell
        '''
        return self._run_applescript(script)
    
    def maximize_window(self) -> bool:
        """Maximize the active window (full screen toggle)."""
        # Note: macOS doesn't have traditional maximize like Windows
        # This triggers full screen mode
        script = '''
        tell application "System Events"
            keystroke "f" using {control down, command down}
        end tell
        '''
        return self._run_applescript(script)
    
    def restore_window(self) -> bool:
        """Restore window to normal size (exit full screen)."""
        # Same as maximize on macOS - toggles full screen
        return self.maximize_window()
    
    def switch_tab_next(self) -> bool:
        """Switch to next tab using Cmd+Shift+]."""
        try:
            pyautogui.hotkey('command', 'shift', ']')
            return True
        except Exception as e:
            logger.error(f"Error switching tab: {e}")
            return False
    
    def switch_tab_prev(self) -> bool:
        """Switch to previous tab using Cmd+Shift+[."""
        try:
            pyautogui.hotkey('command', 'shift', '[')
            return True
        except Exception as e:
            logger.error(f"Error switching tab: {e}")
            return False
    
    def switch_desktop_left(self) -> bool:
        """Switch to left desktop using Ctrl+Left."""
        try:
            pyautogui.hotkey('ctrl', 'left')
            return True
        except Exception as e:
            logger.error(f"Error switching desktop: {e}")
            return False
    
    def switch_desktop_right(self) -> bool:
        """Switch to right desktop using Ctrl+Right."""
        try:
            pyautogui.hotkey('ctrl', 'right')
            return True
        except Exception as e:
            logger.error(f"Error switching desktop: {e}")
            return False
    
    def mission_control(self) -> bool:
        """Show Mission Control using Ctrl+Up."""
        try:
            pyautogui.hotkey('ctrl', 'up')
            return True
        except Exception as e:
            logger.error(f"Error showing mission control: {e}")
            return False
    
    def show_desktop(self) -> bool:
        """Show desktop using F11 or Fn+F11."""
        try:
            # Try F11 first
            pyautogui.press('f11')
            return True
        except Exception as e:
            logger.error(f"Error showing desktop: {e}")
            return False
    
    def close_window(self) -> bool:
        """Close the active window using Cmd+W."""
        try:
            pyautogui.hotkey('command', 'w')
            return True
        except Exception as e:
            logger.error(f"Error closing window: {e}")
            return False
    
    def switch_application(self) -> bool:
        """Switch between applications using Cmd+Tab."""
        try:
            pyautogui.hotkey('command', 'tab')
            return True
        except Exception as e:
            logger.error(f"Error switching application: {e}")
            return False


def test_mac_actions():
    """Test macOS actions."""
    import time
    
    logger.info("Testing macOS actions...")
    logger.info("NOTE: This test will control your system. Close important apps first.")
    logger.info("Test will start in 3 seconds...")
    time.sleep(3)
    
    actions = MacActions()
    
    # Test supported actions
    print("\nSupported actions:")
    for action in actions.get_supported_actions():
        print(f"  - {action}")
    
    # Test specific actions (commented out to prevent accidental execution)
    # Uncomment to test individual actions
    
    # logger.info("Testing Mission Control...")
    # actions.mission_control()
    # time.sleep(2)
    
    # logger.info("Testing desktop switch...")
    # actions.switch_desktop_right()
    # time.sleep(1)
    # actions.switch_desktop_left()
    
    logger.info("Test completed (most tests commented out for safety)")


if __name__ == "__main__":
    test_mac_actions()
