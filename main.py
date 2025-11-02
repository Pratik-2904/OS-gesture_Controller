"""
Main application entry point.
Integrates camera input, gesture recognition, gesture mapping, and OS actions.
"""

import cv2
import time
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from input.camera_stream import CameraStream
from recognition.static_gestures import StaticGestureRecognizer
from recognition.dynamic_gestures import DynamicGestureRecognizer
from mapping.gesture_mapper import GestureMapper
from actions import get_action_handler
from utils.logger import get_logger

logger = get_logger()


class GestureOSController:
    """Main application class for gesture-based OS control."""
    
    def __init__(self, config_path: str = None):
        """
        Initialize the gesture OS controller.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        logger.info("=" * 60)
        logger.info("Initializing Gesture OS Controller")
        logger.info("=" * 60)
        
        # Initialize components
        self.mapper = GestureMapper(config_path)
        settings = self.mapper.get_settings()
        
        # Initialize camera
        camera_index = settings.get('camera_index', 0)
        mirror = settings.get('mirror_camera', True)
        self.camera = CameraStream(camera_index, mirror)
        
        # Initialize gesture recognizers
        self.static_recognizer = StaticGestureRecognizer()
        self.dynamic_recognizer = DynamicGestureRecognizer()
        
        # Initialize action handler
        try:
            self.action_handler = get_action_handler()
        except NotImplementedError as e:
            logger.error(f"Failed to initialize action handler: {e}")
            raise
        
        # Application state
        self.is_running = False
        self.show_debug = settings.get('show_debug_overlay', True)
        self.last_gesture = None
        self.last_action = None
        self.last_action_time = 0
        
        # Gesture stability tracking
        self.gesture_history = []  # Track recent gestures for stability
        self.history_size = 5  # Number of frames to check for stability
        self.min_stable_frames = 3  # Minimum consecutive frames needed
        
        # Dynamic gesture state tracking
        self.is_dynamic_gesture_active = False
        self.dynamic_gesture_cooldown = 0
        
        # Ready gesture tracking for two-phase system
        self.ready_gesture = None
        self.ready_gesture_frames = 0
        self.ready_gesture_hold_threshold = 5  # Frames to hold ready gesture
        self.is_ready_for_dynamic = False
        
        # Post-swipe cooldown to prevent accidental rapid swipes
        self.last_swipe_time = 0
        self.post_swipe_cooldown_sec = settings.get('post_swipe_cooldown_sec', 1.5)  # 1.5 seconds default
        self.ready_gesture_min_hold_sec = settings.get('ready_gesture_min_hold_sec', 0.3)  # 0.3 seconds to re-enable
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("Initialization complete")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)
    
    def _is_gesture_stable(self, gesture: str, confidence: float, is_dynamic: bool = False) -> bool:
        """
        Check if a gesture is stable across multiple frames.
        
        Args:
            gesture: Current detected gesture
            confidence: Confidence of current detection
            is_dynamic: Whether this is a dynamic gesture (swipes don't need stability check)
            
        Returns:
            bool: True if gesture is stable enough to trigger action
        """
        # Dynamic gestures (swipes) are momentary and don't need stability check
        if is_dynamic or gesture.startswith('swipe_'):
            logger.debug(f"Dynamic gesture '{gesture}' - skipping stability check")
            return True
        
        # Add current gesture to history
        self.gesture_history.append((gesture, confidence))
        
        # Keep history at fixed size
        if len(self.gesture_history) > self.history_size:
            self.gesture_history.pop(0)
        
        # Need minimum number of frames
        if len(self.gesture_history) < self.min_stable_frames:
            return False
        
        # Check last N frames for same gesture
        recent_gestures = self.gesture_history[-self.min_stable_frames:]
        
        # All recent frames must have the same gesture
        if all(g[0] == gesture for g in recent_gestures):
            # Calculate average confidence
            avg_confidence = sum(g[1] for g in recent_gestures) / len(recent_gestures)
            
            # Must meet confidence threshold
            if avg_confidence >= confidence:
                logger.debug(f"Gesture '{gesture}' stable across {self.min_stable_frames} frames (avg conf: {avg_confidence:.2f})")
                return True
        
        return False
    
    def _reset_gesture_history(self):
        """Reset gesture history (called after action execution)."""
        self.gesture_history.clear()
    
    def start(self):
        """Start the gesture control application."""
        logger.info("Starting Gesture OS Controller...")
        
        # Start camera
        if not self.camera.start():
            logger.error("Failed to start camera. Exiting.")
            return
        
        self.is_running = True
        logger.info("Application started successfully")
        logger.info("Press 'q' or ESC to quit")
        logger.info("Press 'r' to reload configuration")
        logger.info("Press 'd' to toggle debug overlay")
        
        # Main loop
        self._main_loop()
    
    def _main_loop(self):
        """Main application loop."""
        while self.is_running:
            # Read frame from camera
            success, frame = self.camera.read_frame()
            
            if not success:
                logger.warning("Failed to read frame, retrying...")
                time.sleep(0.1)
                continue
            
            # Process frame for gestures
            gesture_info = self._process_frame(frame)
            
            # Display frame with overlay
            display_frame = self._create_display_frame(frame, gesture_info)
            
            # Handle user input
            self._handle_keyboard_input(display_frame)
    
    def _process_frame(self, frame) -> dict:
        """
        Process frame to detect gestures and execute actions.
        
        Args:
            frame: Input frame from camera
            
        Returns:
            dict: Information about detected gestures and actions
        """
        gesture_info = {
            'static_gesture': None,
            'static_confidence': 0.0,
            'dynamic_gesture': None,
            'dynamic_confidence': 0.0,
            'action': None,
            'landmarks': None,
            'ready_state': False
        }
        
        # Detect static gesture
        static_gesture, static_conf, static_landmarks = self.static_recognizer.detect_gesture(frame)
        gesture_info['static_gesture'] = static_gesture
        gesture_info['static_confidence'] = static_conf
        gesture_info['landmarks'] = static_landmarks
        
        # Check for ready gesture (rock_on) for two-phase dynamic gestures
        # Also check post-swipe cooldown to prevent rapid re-activation
        current_time = time.time()
        time_since_last_swipe = current_time - self.last_swipe_time
        in_post_swipe_cooldown = time_since_last_swipe < self.post_swipe_cooldown_sec
        
        if static_gesture == "rock_on" and static_conf >= 0.75:
            if self.ready_gesture == "rock_on":
                self.ready_gesture_frames += 1
            else:
                self.ready_gesture = "rock_on"
                self.ready_gesture_frames = 1
            
            # Mark as ready if held for required frames AND post-swipe cooldown has passed
            if self.ready_gesture_frames >= self.ready_gesture_hold_threshold:
                if in_post_swipe_cooldown:
                    # Still in cooldown, show warning
                    cooldown_remaining = self.post_swipe_cooldown_sec - time_since_last_swipe
                    if not self.is_ready_for_dynamic:
                        logger.debug(f"⏳ Rock On detected but in cooldown ({cooldown_remaining:.1f}s remaining)")
                    gesture_info['ready_state'] = False
                    gesture_info['cooldown_remaining'] = cooldown_remaining
                else:
                    # Cooldown passed, can activate
                    if not self.is_ready_for_dynamic:
                        self.is_ready_for_dynamic = True
                        gesture_info['ready_state'] = True
                        logger.info(f"🤟 READY for dynamic gestures (Rock On held {self.ready_gesture_frames} frames)")
                    else:
                        gesture_info['ready_state'] = True
        else:
            # Reset ready state if gesture changes
            # BUT: Give a grace period of 5 frames (~0.17s) to allow for movement blur
            if self.is_ready_for_dynamic and static_gesture != "rock_on":
                # Track how long Rock On has been lost
                if not hasattr(self, 'ready_gesture_lost_frames'):
                    self.ready_gesture_lost_frames = 0
                self.ready_gesture_lost_frames += 1
                
                # Only reset if lost for more than grace period
                if self.ready_gesture_lost_frames > 5:  # ~0.17 seconds at 30fps
                    logger.debug(f"❌ Ready gesture lost (after {self.ready_gesture_lost_frames} frames)")
                    self.ready_gesture = None
                    self.ready_gesture_frames = 0
                    self.is_ready_for_dynamic = False
                    self.ready_gesture_lost_frames = 0
                    gesture_info['ready_state'] = False
                else:
                    # Still in grace period, keep ready state
                    logger.debug(f"⏸️ Rock On lost temporarily ({self.ready_gesture_lost_frames}/5 grace frames)")
                    gesture_info['ready_state'] = True  # Keep showing as ready
            else:
                # Rock On is back or was never ready
                if hasattr(self, 'ready_gesture_lost_frames'):
                    self.ready_gesture_lost_frames = 0
                if not self.is_ready_for_dynamic:
                    self.ready_gesture = None
                    self.ready_gesture_frames = 0
                    gesture_info['ready_state'] = False
        
        # Detect dynamic gesture (only if ready)
        dynamic_gesture = None
        dynamic_conf = 0.0
        dynamic_landmarks = None
        
        if self.is_ready_for_dynamic:
            # Pass Rock On landmarks to dynamic recognizer for efficient tracking
            # This allows it to track the Rock On keypoints without re-processing
            dynamic_gesture, dynamic_conf, dynamic_landmarks = self.dynamic_recognizer.detect_gesture(
                frame, 
                is_rock_on=True,
                rock_on_landmarks=static_landmarks  # Reuse landmarks from static detection
            )
            gesture_info['dynamic_gesture'] = dynamic_gesture
            gesture_info['dynamic_confidence'] = dynamic_conf
        else:
            # Not in Rock On mode, just clear history
            # Don't process dynamic gestures when not ready
            self.dynamic_recognizer.position_history.clear()
            self.dynamic_recognizer.rock_on_keypoints_history.clear()
        
        # Update dynamic gesture state
        if dynamic_gesture and dynamic_conf > 0.65:  # Updated to match new threshold
            self.is_dynamic_gesture_active = True
            self.dynamic_gesture_cooldown = 30  # ~1 second at 30fps
            # Reset ready state after dynamic gesture is triggered
            self.is_ready_for_dynamic = False
            self.ready_gesture = None
            self.ready_gesture_frames = 0
            # Record swipe time for post-swipe cooldown
            self.last_swipe_time = time.time()
            logger.debug(f"🕐 Post-swipe cooldown activated ({self.post_swipe_cooldown_sec}s)")
        elif self.dynamic_gesture_cooldown > 0:
            self.dynamic_gesture_cooldown -= 1
            if self.dynamic_gesture_cooldown == 0:
                self.is_dynamic_gesture_active = False
        
        # Use dynamic landmarks if static not available
        if gesture_info['landmarks'] is None and dynamic_landmarks is not None:
            gesture_info['landmarks'] = dynamic_landmarks
        
        # Determine which gesture to use (prioritize dynamic over static)
        # Disable static gestures while dynamic gesture is active or in cooldown
        final_gesture = None
        final_confidence = 0.0
        
        if dynamic_gesture and dynamic_conf > 0.65:  # Updated to match new threshold
            final_gesture = dynamic_gesture
            final_confidence = dynamic_conf
        elif static_gesture and static_conf > 0.8 and not self.is_dynamic_gesture_active:
            # Only allow static gestures when no dynamic gesture is active
            final_gesture = static_gesture
            final_confidence = static_conf
        
        # Check gesture stability before executing action
        if final_gesture:
            # Check if this is a dynamic gesture
            is_dynamic = final_gesture.startswith('swipe_')
            
            # Only proceed if gesture is stable (or is dynamic)
            if self._is_gesture_stable(final_gesture, final_confidence, is_dynamic=is_dynamic):
                action = self.mapper.get_action(final_gesture, final_confidence)
                
                if action:
                    gesture_info['action'] = action
                    
                    # Execute action
                    success = self.action_handler.execute_action(action)
                    
                    if success:
                        self.last_gesture = final_gesture
                        self.last_action = action
                        self.last_action_time = time.time()
                        
                        # Reset history after successful action to prevent repeated triggers
                        self._reset_gesture_history()
                        logger.info(f"Action '{action}' executed successfully, history reset")
        else:
            # No gesture detected, clear history
            if len(self.gesture_history) > 0:
                self.gesture_history.clear()
        
        return gesture_info
    
    def _create_display_frame(self, frame, gesture_info: dict):
        """
        Create display frame with debug overlay.
        
        Args:
            frame: Input frame
            gesture_info: Information about detected gestures
            
        Returns:
            Frame with overlay
        """
        display_frame = frame.copy()
        
        # Draw hand landmarks
        if gesture_info['landmarks']:
            display_frame = self.static_recognizer.draw_landmarks(
                display_frame, 
                gesture_info['landmarks']
            )
        
        # Draw movement trajectory for dynamic gestures
        display_frame = self.dynamic_recognizer.draw_trajectory(display_frame)
        
        if self.show_debug:
            # Draw debug overlay
            h, w = display_frame.shape[:2]
            
            # Semi-transparent overlay for text background
            overlay = display_frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, 180), (0, 0, 0), -1)
            display_frame = cv2.addWeighted(display_frame, 0.7, overlay, 0.3, 0)
            
            # Display ready state for two-phase gestures
            y_offset = 30
            if gesture_info.get('ready_state', False):
                text = "🤟 READY for dynamic gestures!"
                cv2.putText(display_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                y_offset += 35
            elif gesture_info.get('cooldown_remaining'):
                # Show cooldown status
                cooldown_remaining = gesture_info['cooldown_remaining']
                text = f"⏳ Cooldown: {cooldown_remaining:.1f}s"
                cv2.putText(display_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)  # Orange color
                y_offset += 35
            
            # Display detected gestures
            if gesture_info['static_gesture']:
                text = f"Static: {gesture_info['static_gesture']} ({gesture_info['static_confidence']:.2f})"
                cv2.putText(display_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                y_offset += 30
            
            if gesture_info['dynamic_gesture']:
                text = f"Dynamic: {gesture_info['dynamic_gesture']} ({gesture_info['dynamic_confidence']:.2f})"
                cv2.putText(display_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 128, 0), 2)
                y_offset += 30
            
            # Display action
            if gesture_info['action']:
                text = f"Action: {gesture_info['action']}"
                cv2.putText(display_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            elif self.last_action:
                # Show last action with timeout indicator
                time_since = time.time() - self.last_action_time
                if time_since < 2.0:  # Show for 2 seconds
                    text = f"Last: {self.last_action}"
                    alpha = 1.0 - (time_since / 2.0)
                    color = (0, int(255 * alpha), 0)
                    cv2.putText(display_frame, text, (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Controls and instructions
            help_y = h - 50
            cv2.putText(display_frame, "Press 'q' to quit | 'r' to reload | 'd' to toggle debug", 
                       (10, help_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # Two-phase gesture hint
            cv2.putText(display_frame, "Hold Rock On gesture (thumb+index+pinky) to enable swipes", 
                       (10, help_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 255), 1)
        
        return display_frame
    
    def _handle_keyboard_input(self, frame):
        """
        Handle keyboard input.
        
        Args:
            frame: Frame to display
        """
        should_quit = self.camera.display_frame(frame, "Gesture OS Control")
        
        if should_quit:
            self.stop()
            return
        
        # Additional key handling
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('r'):
            logger.info("Reloading configuration...")
            self.mapper.reload_config()
            logger.info("Configuration reloaded")
        
        elif key == ord('d'):
            self.show_debug = not self.show_debug
            logger.info(f"Debug overlay: {'ON' if self.show_debug else 'OFF'}")
        
        elif key == ord('h'):
            self._show_help()
    
    def _show_help(self):
        """Display help information."""
        logger.info("\n" + "=" * 60)
        logger.info("GESTURE OS CONTROL - HELP")
        logger.info("=" * 60)
        logger.info("\nKeyboard Controls:")
        logger.info("  q / ESC  - Quit application")
        logger.info("  r        - Reload configuration")
        logger.info("  d        - Toggle debug overlay")
        logger.info("  h        - Show this help")
        logger.info("\nConfigured Gestures:")
        
        for name, config in self.mapper.get_all_gestures().items():
            logger.info(f"  {name:20} -> {config['action']:20} ({config['description']})")
        
        logger.info("\nSupported Actions:")
        for action in self.action_handler.get_supported_actions():
            logger.info(f"  - {action}")
        
        logger.info("=" * 60 + "\n")
    
    def stop(self):
        """Stop the application and cleanup resources."""
        logger.info("Stopping Gesture OS Controller...")
        
        self.is_running = False
        
        # Cleanup resources
        self.camera.stop()
        self.static_recognizer.close()
        self.dynamic_recognizer.close()
        
        logger.info("Application stopped successfully")
        logger.info("=" * 60)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Gesture-based OS Control Application"
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file (default: config/gestures.json)'
    )
    parser.add_argument(
        '--help-gestures',
        action='store_true',
        help='Show available gestures and exit'
    )
    
    args = parser.parse_args()
    
    try:
        controller = GestureOSController(args.config)
        
        if args.help_gestures:
            controller._show_help()
            return
        
        controller.start()
        
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
