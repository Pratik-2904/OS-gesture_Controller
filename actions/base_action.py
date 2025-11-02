"""
Base action class for OS-level actions.
Defines the interface that platform-specific implementations must follow.
"""

from abc import ABC, abstractmethod
from utils.logger import get_logger

logger = get_logger()


class BaseAction(ABC):
    """Abstract base class for OS actions."""
    
    def __init__(self):
        """Initialize the action handler."""
        self.platform = self._get_platform()
        logger.info(f"Action handler initialized for platform: {self.platform}")
    
    @abstractmethod
    def _get_platform(self) -> str:
        """
        Get the platform name.
        
        Returns:
            str: Platform name (e.g., 'macOS', 'Windows', 'Linux')
        """
        pass
    
    @abstractmethod
    def minimize_window(self) -> bool:
        """
        Minimize the active window.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def maximize_window(self) -> bool:
        """
        Maximize the active window.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def restore_window(self) -> bool:
        """
        Restore window to normal size.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def switch_tab_next(self) -> bool:
        """
        Switch to the next tab (Cmd+Tab / Ctrl+Tab).
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def switch_tab_prev(self) -> bool:
        """
        Switch to the previous tab.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def switch_desktop_left(self) -> bool:
        """
        Switch to the virtual desktop on the left.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def switch_desktop_right(self) -> bool:
        """
        Switch to the virtual desktop on the right.
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def mission_control(self) -> bool:
        """
        Show mission control (macOS) or task view (Windows).
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def show_desktop(self) -> bool:
        """
        Show the desktop (minimize all windows).
        
        Returns:
            bool: True if successful, False otherwise
        """
        pass
    
    def execute_action(self, action_name: str) -> bool:
        """
        Execute an action by name.
        
        Args:
            action_name: Name of the action to execute
            
        Returns:
            bool: True if successful, False otherwise
        """
        # Map action names to methods
        action_map = {
            'minimize_window': self.minimize_window,
            'maximize_window': self.maximize_window,
            'restore_window': self.restore_window,
            'switch_tab_next': self.switch_tab_next,
            'switch_tab_prev': self.switch_tab_prev,
            'switch_desktop_left': self.switch_desktop_left,
            'switch_desktop_right': self.switch_desktop_right,
            'mission_control': self.mission_control,
            'show_desktop': self.show_desktop,
        }
        
        if action_name not in action_map:
            logger.warning(f"Unknown action: {action_name}")
            return False
        
        try:
            logger.info(f"Executing action: {action_name}")
            result = action_map[action_name]()
            
            if result:
                logger.info(f"Action '{action_name}' executed successfully")
            else:
                logger.warning(f"Action '{action_name}' failed")
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing action '{action_name}': {e}")
            return False
    
    def get_supported_actions(self) -> list:
        """
        Get list of supported action names.
        
        Returns:
            list: List of action names
        """
        return [
            'minimize_window',
            'maximize_window',
            'restore_window',
            'switch_tab_next',
            'switch_tab_prev',
            'switch_desktop_left',
            'switch_desktop_right',
            'mission_control',
            'show_desktop',
        ]
