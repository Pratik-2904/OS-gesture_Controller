"""
Action modules for OS-level control.
Automatically selects the correct platform-specific implementation.
"""

import platform
from .base_action import BaseAction
from utils.logger import get_logger

logger = get_logger()


def get_action_handler() -> BaseAction:
    """
    Get the appropriate action handler for the current platform.
    
    Returns:
        BaseAction: Platform-specific action handler
    
    Raises:
        NotImplementedError: If platform is not supported
    """
    system = platform.system()
    
    if system == "Darwin":  # macOS
        from .mac_actions import MacActions
        logger.info("Using macOS action handler")
        return MacActions()
    
    elif system == "Windows":
        from .win_actions import WindowsActions
        logger.info("Using Windows action handler")
        return WindowsActions()
    
    elif system == "Linux":
        # TODO: Implement Linux action handler
        logger.error("Linux is not yet supported")
        raise NotImplementedError("Linux support coming soon")
    
    else:
        logger.error(f"Unsupported platform: {system}")
        raise NotImplementedError(f"Platform '{system}' is not supported")


__all__ = ['BaseAction', 'get_action_handler']
