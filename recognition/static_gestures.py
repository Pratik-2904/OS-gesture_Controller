"""
Static gesture recognition module.
Detects static hand poses like open palm, fist, peace sign, thumbs up/down.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Dict, Tuple
from utils.logger import get_logger

logger = get_logger()


class StaticGestureRecognizer:
    """Recognizes static hand gestures using MediaPipe Hands."""
    
    def __init__(self, min_detection_confidence: float = 0.7, min_tracking_confidence: float = 0.5):
        """
        Initialize the static gesture recognizer.
        
        Args:
            min_detection_confidence: Minimum confidence for hand detection (0.0-1.0)
            min_tracking_confidence: Minimum confidence for hand tracking (0.0-1.0)
        """
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,  # Track one hand for now
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        logger.info(f"Static gesture recognizer initialized (detection: {min_detection_confidence}, tracking: {min_tracking_confidence})")
    
    def detect_gesture(self, frame: np.ndarray) -> Tuple[Optional[str], float, Optional[any]]:
        """
        Detect static gesture in the given frame.
        
        Args:
            frame: Input frame (BGR format from OpenCV)
            
        Returns:
            Tuple[Optional[str], float, Optional[any]]: (gesture_name, confidence, hand_landmarks)
        """
        # Convert BGR to RGB for MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(frame_rgb)
        
        if not results.multi_hand_landmarks:
            return None, 0.0, None
        
        # Get the first hand's landmarks
        hand_landmarks = results.multi_hand_landmarks[0]
        
        # Analyze landmarks to identify gesture
        gesture, confidence = self._classify_gesture(hand_landmarks, frame.shape)
        
        return gesture, confidence, hand_landmarks
    
    def _classify_gesture(self, landmarks, image_shape: Tuple[int, int, int]) -> Tuple[Optional[str], float]:
        """
        Classify the gesture based on hand landmarks.
        
        Args:
            landmarks: MediaPipe hand landmarks
            image_shape: Shape of the input image (height, width, channels)
            
        Returns:
            Tuple[Optional[str], float]: (gesture_name, confidence)
        """
        # Extract landmark positions
        lm_list = []
        for lm in landmarks.landmark:
            lm_list.append([lm.x, lm.y, lm.z])
        
        # Calculate finger states (extended or not)
        fingers_up = self._count_fingers(lm_list)
        
        # Classify based on finger states
        gesture, confidence = self._identify_gesture_from_fingers(fingers_up, lm_list)
        
        return gesture, confidence
    
    def _count_fingers(self, lm_list: list) -> list:
        """
        Determine which fingers are extended.
        
        Args:
            lm_list: List of landmark coordinates
            
        Returns:
            list: [thumb, index, middle, ring, pinky] - 1 if extended, 0 if folded
        """
        fingers = []
        
        # Thumb: More robust detection based on hand orientation
        thumb_tip = lm_list[4]
        thumb_mcp = lm_list[2]  # Base of thumb
        wrist = lm_list[0]
        
        # Calculate thumb extension using distance from palm center
        palm_center_x = (lm_list[0][0] + lm_list[5][0] + lm_list[17][0]) / 3
        thumb_dist = abs(thumb_tip[0] - palm_center_x)
        
        # Thumb is extended if it's far from palm center
        thumb_extended = thumb_dist > 0.08
        fingers.append(1 if thumb_extended else 0)
        
        # Other fingers: Check if tip is above PIP joint with threshold
        finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
        finger_pips = [6, 10, 14, 18]
        
        for tip_id, pip_id in zip(finger_tips, finger_pips):
            # Finger is extended if tip is significantly above PIP joint
            # Using threshold to avoid jitter
            extended = lm_list[tip_id][1] < (lm_list[pip_id][1] - 0.02)
            fingers.append(1 if extended else 0)
        
        return fingers
    
    def _identify_gesture_from_fingers(self, fingers: list, lm_list: list) -> Tuple[Optional[str], float]:
        """
        Identify gesture based on which fingers are up.
        
        Args:
            fingers: List of finger states [thumb, index, middle, ring, pinky]
            lm_list: List of landmark coordinates
            
        Returns:
            Tuple[Optional[str], float]: (gesture_name, confidence)
        """
        # Count total fingers up
        total_fingers = sum(fingers)
        
        # Open palm - all 5 fingers extended
        if fingers == [1, 1, 1, 1, 1]:
            return "open_palm", 0.9
        
        # Allow slight variation for open palm (at least 4 fingers clearly up)
        if total_fingers >= 4 and fingers[1] == 1 and fingers[2] == 1:
            return "open_palm", 0.85
        
        # Fist - all fingers folded
        if total_fingers == 0:
            return "fist", 0.95
        
        # Peace sign - ONLY index and middle finger up (strict)
        if fingers == [0, 1, 1, 0, 0]:
            return "peace_sign", 0.9
        
        # --- ROCK ON / READY GESTURE (Thumb + Index + Pinky) ---
        # This is used as the ready gesture for dynamic swipes
        if fingers == [1, 1, 0, 0, 1]:
            # Verify the configuration is correct
            thumb_tip = lm_list[4]
            index_tip = lm_list[8]
            pinky_tip = lm_list[20]
            middle_tip = lm_list[12]
            ring_tip = lm_list[16]
            
            # Middle and ring should be curled (tips below their PIP joints)
            middle_curled = lm_list[12][1] > lm_list[10][1]
            ring_curled = lm_list[16][1] > lm_list[14][1]
            
            if middle_curled and ring_curled:
                return "rock_on", 0.92
        
        # Thumbs up - only thumb extended, pointing upward (works with back of hand too)
        if fingers == [1, 0, 0, 0, 0]:
            thumb_tip = lm_list[4]
            wrist = lm_list[0]
            thumb_mcp = lm_list[2]
            index_mcp = lm_list[5]
            
            # Calculate thumb direction vector
            thumb_vector_y = thumb_tip[1] - wrist[1]
            
            # Calculate hand orientation (is it palm or back of hand?)
            # Check distance between thumb and index MCP
            thumb_index_dist = abs(thumb_tip[0] - index_mcp[0])
            
            # Thumb up: tip should be above wrist AND above all finger MCPs
            # Works for both palm and back of hand
            thumb_above_wrist = thumb_tip[1] < wrist[1]
            thumb_above_fingers = thumb_tip[1] < min(lm_list[5][1], lm_list[9][1], lm_list[13][1], lm_list[17][1])
            
            if thumb_above_wrist and thumb_above_fingers:
                return "thumbs_up", 0.88
        
        # Thumbs down - only thumb extended, pointing down
        if fingers == [1, 0, 0, 0, 0]:
            thumb_tip = lm_list[4]
            wrist = lm_list[0]
            thumb_mcp = lm_list[2]
            index_mcp = lm_list[5]
            
            # Calculate thumb direction vector
            thumb_vector_y = thumb_tip[1] - wrist[1]
            
            # Thumb down: tip should be below wrist AND below all finger MCPs
            # Works for both palm and back of hand
            thumb_below_wrist = thumb_tip[1] > wrist[1]
            thumb_below_fingers = thumb_tip[1] > max(lm_list[5][1], lm_list[9][1], lm_list[13][1], lm_list[17][1])
            
            if thumb_below_wrist and thumb_below_fingers:
                return "thumbs_down", 0.88
        
        # Pointing gesture - only index finger up
        if fingers == [0, 1, 0, 0, 0]:
            return "pointing", 0.85
        
        # Unknown gesture - return None to avoid false detections
        return None, 0.0
    
    def draw_landmarks(self, frame: np.ndarray, hand_landmarks) -> np.ndarray:
        """
        Draw hand landmarks on the frame.
        
        Args:
            frame: Input frame
            hand_landmarks: MediaPipe hand landmarks
            
        Returns:
            np.ndarray: Frame with landmarks drawn
        """
        if hand_landmarks is None:
            return frame
        
        self.mp_drawing.draw_landmarks(
            frame,
            hand_landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_drawing_styles.get_default_hand_landmarks_style(),
            self.mp_drawing_styles.get_default_hand_connections_style()
        )
        
        return frame
    
    def close(self):
        """Release resources."""
        self.hands.close()
        logger.info("Static gesture recognizer closed")


def test_static_gestures():
    """Test function for static gesture recognition."""
    import sys
    sys.path.append('..')
    from input.camera_stream import CameraStream
    
    logger.info("Testing static gesture recognition...")
    
    recognizer = StaticGestureRecognizer()
    
    with CameraStream() as camera:
        logger.info("Camera started. Show gestures to the camera. Press 'q' to quit.")
        
        while True:
            success, frame = camera.read_frame()
            
            if not success:
                break
            
            # Detect gesture
            gesture, confidence, landmarks = recognizer.detect_gesture(frame)
            
            # Draw landmarks
            if landmarks:
                frame = recognizer.draw_landmarks(frame, landmarks)
            
            # Display gesture name
            if gesture:
                text = f"{gesture.upper()} ({confidence:.2f})"
                cv2.putText(frame, text, (10, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                logger.debug(f"Detected: {text}")
            else:
                cv2.putText(frame, "No gesture detected", (10, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Display instructions
            cv2.putText(frame, "Press 'q' to quit", (10, frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            if camera.display_frame(frame):
                break
    
    recognizer.close()
    logger.info("Test completed")


if __name__ == "__main__":
    test_static_gestures()
