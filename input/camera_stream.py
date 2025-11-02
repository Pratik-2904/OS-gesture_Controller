"""
Camera input module for capturing video frames from the webcam.
Handles camera initialization, frame capture, and display.
"""

import cv2
import numpy as np
from typing import Optional, Tuple
from utils.logger import get_logger

logger = get_logger()


class CameraStream:
    """Manages camera input stream for gesture detection."""
    
    def __init__(self, camera_index: int = 0, mirror: bool = True):
        """
        Initialize the camera stream.
        
        Args:
            camera_index: Index of the camera device (default: 0)
            mirror: Whether to mirror the camera feed horizontally (default: True)
        """
        self.camera_index = camera_index
        self.mirror = mirror
        self.capture = None
        self.is_running = False
        self.frame_width = 1280
        self.frame_height = 720
        
        logger.info(f"Initializing camera stream (index: {camera_index}, mirror: {mirror})")
    
    def start(self) -> bool:
        """
        Start the camera capture.
        
        Returns:
            bool: True if camera started successfully, False otherwise
        """
        try:
            self.capture = cv2.VideoCapture(self.camera_index)
            
            if not self.capture.isOpened():
                logger.error(f"Failed to open camera at index {self.camera_index}")
                return False
            
            # Set camera properties for better performance
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.capture.set(cv2.CAP_PROP_FPS, 30)
            
            # Get actual resolution (might differ from requested)
            self.frame_width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.frame_height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            self.is_running = True
            logger.info(f"Camera started successfully - Resolution: {self.frame_width}x{self.frame_height}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting camera: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a single frame from the camera.
        
        Returns:
            Tuple[bool, Optional[np.ndarray]]: (success, frame)
                - success: True if frame was read successfully
                - frame: The captured frame as numpy array, or None if failed
        """
        if not self.is_running or self.capture is None:
            logger.warning("Attempted to read frame but camera is not running")
            return False, None
        
        success, frame = self.capture.read()
        
        if not success:
            logger.warning("Failed to read frame from camera")
            return False, None
        
        # Mirror the frame if enabled (more intuitive for user)
        if self.mirror:
            frame = cv2.flip(frame, 1)
        
        return True, frame
    
    def display_frame(self, frame: np.ndarray, window_name: str = "Gesture Control") -> bool:
        """
        Display a frame in a window.
        
        Args:
            frame: The frame to display
            window_name: Name of the display window
            
        Returns:
            bool: True if user pressed 'q' to quit, False otherwise
        """
        cv2.imshow(window_name, frame)
        
        # Check if user pressed 'q' or ESC to quit
        key = cv2.waitKey(1) & 0xFF
        return key == ord('q') or key == 27  # 27 is ESC key
    
    def stop(self):
        """Stop the camera capture and release resources."""
        if self.capture is not None:
            self.capture.release()
            self.is_running = False
            logger.info("Camera stopped and resources released")
        
        cv2.destroyAllWindows()
    
    def get_frame_dimensions(self) -> Tuple[int, int]:
        """
        Get the current frame dimensions.
        
        Returns:
            Tuple[int, int]: (width, height)
        """
        return self.frame_width, self.frame_height
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


def test_camera():
    """Test function to verify camera functionality."""
    logger.info("Testing camera stream...")
    
    with CameraStream() as camera:
        if not camera.is_running:
            logger.error("Camera failed to start")
            return
        
        logger.info("Camera is running. Press 'q' or ESC to quit...")
        
        while True:
            success, frame = camera.read_frame()
            
            if not success:
                logger.error("Failed to read frame")
                break
            
            # Add text overlay
            cv2.putText(frame, "Press 'q' or ESC to quit", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Display the frame
            if camera.display_frame(frame):
                logger.info("User requested quit")
                break


if __name__ == "__main__":
    test_camera()
