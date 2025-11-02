"""
Gesture mapping module.
Maps detected gestures to OS actions based on configuration.
"""

import json
import time
from pathlib import Path
from typing import Dict, Optional, Any
from utils.logger import get_logger

logger = get_logger()


class GestureMapper:
    """Maps gestures to OS actions based on configuration."""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the gesture mapper.
        
        Args:
            config_path: Path to gestures.json config file
        """
        if config_path is None:
            # Default to config/gestures.json in project root
            project_root = Path(__file__).parent.parent
            config_path = project_root / 'config' / 'gestures.json'
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        # Track last gesture execution time for cooldown
        self.last_execution_time: Dict[str, float] = {}
        
        logger.info(f"Gesture mapper initialized with config: {self.config_path}")
        logger.debug(f"Loaded {len(self.config.get('gestures', {}))} gesture mappings")
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Load gesture configuration from JSON file.
        
        Returns:
            Dict: Configuration dictionary
        """
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            
            logger.info(f"Configuration loaded successfully from {self.config_path}")
            return config
            
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {self.config_path}")
            return self._get_default_config()
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration if file loading fails.
        
        Returns:
            Dict: Default configuration
        """
        logger.warning("Using default gesture configuration")
        return {
            "gestures": {
                "open_palm": {
                    "action": "maximize_window",
                    "description": "Maximize window",
                    "confidence_threshold": 0.7
                },
                "fist": {
                    "action": "minimize_window",
                    "description": "Minimize window",
                    "confidence_threshold": 0.7
                },
                "swipe_left": {
                    "action": "switch_desktop_left",
                    "description": "Switch to left desktop",
                    "confidence_threshold": 0.6,
                    "dynamic": True
                },
                "swipe_right": {
                    "action": "switch_desktop_right",
                    "description": "Switch to right desktop",
                    "confidence_threshold": 0.6,
                    "dynamic": True
                }
            },
            "settings": {
                "gesture_cooldown_ms": 1000,
                "detection_fps": 30,
                "camera_index": 0,
                "mirror_camera": True,
                "show_debug_overlay": True
            }
        }
    
    def reload_config(self):
        """Reload configuration from file."""
        logger.info("Reloading configuration...")
        self.config = self._load_config()
    
    def get_action(self, gesture_name: str, confidence: float) -> Optional[str]:
        """
        Get the OS action for a detected gesture.
        
        Args:
            gesture_name: Name of the detected gesture
            confidence: Confidence score of the detection (0.0-1.0)
            
        Returns:
            Optional[str]: Action name to execute, or None if gesture not mapped or below threshold
        """
        gestures = self.config.get('gestures', {})
        
        if gesture_name not in gestures:
            logger.debug(f"Gesture '{gesture_name}' not found in configuration")
            return None
        
        gesture_config = gestures[gesture_name]
        threshold = gesture_config.get('confidence_threshold', 0.7)
        
        # Check confidence threshold
        if confidence < threshold:
            logger.debug(f"Gesture '{gesture_name}' confidence {confidence:.2f} below threshold {threshold:.2f}")
            return None
        
        # Check cooldown
        if not self._check_cooldown(gesture_name):
            logger.debug(f"Gesture '{gesture_name}' still in cooldown period")
            return None
        
        action = gesture_config.get('action')
        
        if action:
            logger.info(f"Mapped gesture '{gesture_name}' (confidence: {confidence:.2f}) to action '{action}'")
            self._update_last_execution(gesture_name)
        
        return action
    
    def _check_cooldown(self, gesture_name: str) -> bool:
        """
        Check if enough time has passed since last execution of this gesture.
        
        Args:
            gesture_name: Name of the gesture
            
        Returns:
            bool: True if cooldown period has passed, False otherwise
        """
        cooldown_ms = self.config.get('settings', {}).get('gesture_cooldown_ms', 1000)
        cooldown_seconds = cooldown_ms / 1000.0
        
        last_time = self.last_execution_time.get(gesture_name, 0)
        current_time = time.time()
        
        return (current_time - last_time) >= cooldown_seconds
    
    def _update_last_execution(self, gesture_name: str):
        """
        Update the last execution time for a gesture.
        
        Args:
            gesture_name: Name of the gesture
        """
        self.last_execution_time[gesture_name] = time.time()
    
    def get_gesture_description(self, gesture_name: str) -> Optional[str]:
        """
        Get description for a gesture.
        
        Args:
            gesture_name: Name of the gesture
            
        Returns:
            Optional[str]: Description of the gesture, or None if not found
        """
        gestures = self.config.get('gestures', {})
        if gesture_name in gestures:
            return gestures[gesture_name].get('description', '')
        return None
    
    def get_all_gestures(self) -> Dict[str, Any]:
        """
        Get all configured gestures.
        
        Returns:
            Dict[str, Any]: Dictionary of all gestures and their configurations
        """
        return self.config.get('gestures', {})
    
    def get_settings(self) -> Dict[str, Any]:
        """
        Get application settings.
        
        Returns:
            Dict[str, Any]: Dictionary of settings
        """
        return self.config.get('settings', {})
    
    def is_dynamic_gesture(self, gesture_name: str) -> bool:
        """
        Check if a gesture is dynamic (requires movement tracking).
        
        Args:
            gesture_name: Name of the gesture
            
        Returns:
            bool: True if dynamic, False if static
        """
        gestures = self.config.get('gestures', {})
        if gesture_name in gestures:
            return gestures[gesture_name].get('dynamic', False)
        return False
    
    def save_config(self, new_config: Dict[str, Any]):
        """
        Save a new configuration to file.
        
        Args:
            new_config: New configuration dictionary
        """
        try:
            with open(self.config_path, 'w') as f:
                json.dump(new_config, f, indent=2)
            
            logger.info(f"Configuration saved to {self.config_path}")
            self.config = new_config
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")


def test_gesture_mapper():
    """Test function for gesture mapper."""
    logger.info("Testing gesture mapper...")
    
    mapper = GestureMapper()
    
    # Test getting actions for gestures
    test_gestures = [
        ("open_palm", 0.85),
        ("fist", 0.9),
        ("swipe_left", 0.7),
        ("unknown_gesture", 0.9),
        ("open_palm", 0.5),  # Below threshold
    ]
    
    for gesture, confidence in test_gestures:
        action = mapper.get_action(gesture, confidence)
        description = mapper.get_gesture_description(gesture)
        
        print(f"\nGesture: {gesture} (confidence: {confidence})")
        print(f"  Action: {action}")
        print(f"  Description: {description}")
        print(f"  Dynamic: {mapper.is_dynamic_gesture(gesture)}")
    
    # Test cooldown
    print("\n--- Testing cooldown ---")
    action1 = mapper.get_action("fist", 0.9)
    print(f"First execution: {action1}")
    
    action2 = mapper.get_action("fist", 0.9)
    print(f"Immediate re-execution: {action2}")
    
    print("Waiting for cooldown...")
    time.sleep(1.1)
    
    action3 = mapper.get_action("fist", 0.9)
    print(f"After cooldown: {action3}")
    
    # Display all gestures
    print("\n--- All configured gestures ---")
    for name, config in mapper.get_all_gestures().items():
        print(f"{name}: {config['action']} - {config['description']}")
    
    logger.info("Test completed")


if __name__ == "__main__":
    test_gesture_mapper()
