"""
Dynamic gesture recognition module.
Detects dynamic hand movements like swipes (left, right, up, down).
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from typing import Optional, Tuple, Deque
from utils.logger import get_logger

logger = get_logger()


class DynamicGestureRecognizer:
    """Recognizes dynamic hand gestures using hand movement tracking."""
    
    def __init__(self, history_size: int = 5, min_movement_threshold: float = 0.12):
        """
        Initialize the dynamic gesture recognizer.
        
        Args:
            history_size: Minimum frames needed to detect movement (reduced for responsiveness)
            min_movement_threshold: Minimum movement distance to trigger gesture (0.0-1.0)
        """
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.75,
            min_tracking_confidence=0.65
        )
        
        self.history_size = history_size  # Reduced from 10 to 5 for faster response
        self.min_movement_threshold = min_movement_threshold
        
        # Track hand position history (now tracking multiple keypoints for Rock On gesture)
        self.position_history: Deque[Tuple[float, float]] = deque(maxlen=history_size)
        
        # Track Rock On keypoints (thumb tip, index tip, pinky tip) for better swipe detection
        self.rock_on_keypoints_history: Deque[dict] = deque(maxlen=history_size)
        
        # Cooldown to prevent repeated detection (relies on post-swipe cooldown in main.py)
        self.last_gesture_frame = 0
        self.cooldown_frames = 10  # Reduced from 20 to 10 (~0.33s at 30fps, main cooldown is 1.5s)
        self.frame_count = 0
        
        logger.info(f"Dynamic gesture recognizer initialized (history: {history_size}, threshold: {min_movement_threshold})")
    
    def detect_gesture(self, frame: np.ndarray, is_rock_on: bool = False, rock_on_landmarks: Optional[any] = None) -> Tuple[Optional[str], float, Optional[any]]:
        """
        Detect dynamic gesture in the given frame.
        
        Args:
            frame: Input frame (BGR format from OpenCV)
            is_rock_on: Whether Rock On gesture is active (for multi-point tracking)
            rock_on_landmarks: Hand landmarks when Rock On is detected (to avoid re-processing)
            
        Returns:
            Tuple[Optional[str], float, Optional[any]]: (gesture_name, confidence, hand_landmarks)
        """
        self.frame_count += 1
        
        # If Rock On landmarks provided, use them directly (already processed by static recognizer)
        if is_rock_on and rock_on_landmarks is not None:
            hand_landmarks = rock_on_landmarks
        else:
            # Convert BGR to RGB for MediaPipe
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame
            results = self.hands.process(frame_rgb)
            
            if not results.multi_hand_landmarks:
                # Reset position history if hand is lost
                self.position_history.clear()
                self.rock_on_keypoints_history.clear()
                return None, 0.0, None
            
            # Get the first hand's landmarks
            hand_landmarks = results.multi_hand_landmarks[0]
        
        # If Rock On gesture is active, track multiple keypoints for better accuracy
        if is_rock_on:
            # Track thumb tip (4), index tip (8), and pinky tip (20)
            thumb_tip = hand_landmarks.landmark[4]
            index_tip = hand_landmarks.landmark[8]
            pinky_tip = hand_landmarks.landmark[20]
            
            # Calculate center of these three points for robust tracking
            rock_on_center_x = (thumb_tip.x + index_tip.x + pinky_tip.x) / 3
            rock_on_center_y = (thumb_tip.y + index_tip.y + pinky_tip.y) / 3
            hand_center = (rock_on_center_x, rock_on_center_y)
            
            # Store keypoints for trajectory visualization
            self.rock_on_keypoints_history.append({
                'thumb': (thumb_tip.x, thumb_tip.y),
                'index': (index_tip.x, index_tip.y),
                'pinky': (pinky_tip.x, pinky_tip.y),
                'center': hand_center
            })
            
            logger.debug(f"🤟 Tracking Rock On movement: center=({rock_on_center_x:.3f}, {rock_on_center_y:.3f})")
        else:
            # Not in Rock On mode, clear history
            self.position_history.clear()
            self.rock_on_keypoints_history.clear()
            return None, 0.0, hand_landmarks
        
        # Add to history
        self.position_history.append(hand_center)
        
        # Detect gesture as soon as we have minimum required frames (not waiting for full buffer)
        # This makes detection much more responsive!
        gesture = None
        confidence = 0.0
        
        min_frames_required = 3  # Need at least 3 frames to detect movement direction
        
        if len(self.position_history) >= min_frames_required:
            # Check every frame if cooldown is over (no need to wait for full history)
            if self.frame_count - self.last_gesture_frame >= self.cooldown_frames:
                gesture, confidence = self._analyze_movement(is_rock_on)
                
                if gesture:
                    self.last_gesture_frame = self.frame_count
                    # Clear history after detection for clean next gesture
                    self.position_history.clear()
                    self.rock_on_keypoints_history.clear()
                    logger.info(f"✅ Dynamic gesture detected: {gesture} (confidence: {confidence:.2f})")
        
        return gesture, confidence, hand_landmarks
    
    def _analyze_movement(self, is_rock_on: bool = False) -> Tuple[Optional[str], float]:
        """
        Analyze hand movement from position history.
        
        Args:
            is_rock_on: Whether Rock On gesture is active (affects confidence calculation)
        
        Returns:
            Tuple[Optional[str], float]: (gesture_name, confidence)
        """
        if len(self.position_history) < 2:
            return None, 0.0
        
        # Calculate movement vector from oldest to newest position
        start_pos = self.position_history[0]
        end_pos = self.position_history[-1]
        
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        
        # Calculate total movement distance
        distance = np.sqrt(dx**2 + dy**2)
        
        # Check if movement exceeds threshold
        if distance < self.min_movement_threshold:
            logger.debug(f"Movement too small: {distance:.3f} < {self.min_movement_threshold:.3f} (dx:{dx:.3f}, dy:{dy:.3f})")
            return None, 0.0
        
        logger.debug(f"Movement detected: distance={distance:.3f}, dx={dx:.3f}, dy={dy:.3f}")
        
        # For Rock On gesture, validate that all keypoints moved in same direction
        if is_rock_on and len(self.rock_on_keypoints_history) >= 2:
            consistency_bonus = self._check_rock_on_consistency()
        else:
            consistency_bonus = 0.0
        
        # Calculate movement consistency (check if movement is smooth and in one direction)
        direction_changes = 0
        prev_dx = 0
        prev_dy = 0
        
        for i in range(1, len(self.position_history)):
            curr_pos = self.position_history[i]
            prev_pos = self.position_history[i-1]
            
            curr_dx = curr_pos[0] - prev_pos[0]
            curr_dy = curr_pos[1] - prev_pos[1]
            
            # Check if direction changed significantly
            if prev_dx != 0 and (curr_dx * prev_dx < 0):  # X direction changed
                direction_changes += 1
            if prev_dy != 0 and (curr_dy * prev_dy < 0):  # Y direction changed
                direction_changes += 1
                
            prev_dx = curr_dx
            prev_dy = curr_dy
        
        # Reduce confidence if too many direction changes (jittery movement)
        consistency_penalty = direction_changes * 0.1
        
        # Determine direction based on dominant axis
        abs_dx = abs(dx)
        abs_dy = abs(dy)
        
        # Require clear dominance of one axis (reduced threshold since we have 2s cooldown for separation)
        axis_ratio = max(abs_dx, abs_dy) / (min(abs_dx, abs_dy) + 0.001)
        if axis_ratio < 1.3:  # Reduced from 1.4 - more responsive since cooldown prevents false triggers
            logger.debug(f"Movement not clear - axis_ratio: {axis_ratio:.2f} < 1.3 (dx:{abs_dx:.3f}, dy:{abs_dy:.3f})")
            return None, 0.0
        
        # Calculate confidence based on movement distance and consistency
        base_confidence = min(distance / (self.min_movement_threshold * 1.5), 1.0)
        confidence = max(0.0, base_confidence - consistency_penalty + consistency_bonus)
        
        # Minimum confidence threshold (reduced since cooldown prevents false positives)
        if confidence < 0.65:  # Reduced from 0.70 for faster response
            logger.debug(f"Confidence too low: {confidence:.2f} < 0.65 (base:{base_confidence:.2f}, penalty:{consistency_penalty:.2f}, bonus:{consistency_bonus:.2f})")
            return None, 0.0
        
        # Horizontal movement (dominant X)
        if abs_dx > abs_dy:
            if dx > 0:
                return "swipe_right", confidence
            else:
                return "swipe_left", confidence
        
        # Vertical movement (dominant Y)
        else:
            if dy > 0:
                return "swipe_down", confidence
            else:
                return "swipe_up", confidence
    
    def _check_rock_on_consistency(self) -> float:
        """
        Check if all Rock On keypoints (thumb, index, pinky) moved in same direction.
        This improves gesture recognition accuracy.
        
        Returns:
            float: Consistency bonus (0.0 to 0.1)
        """
        if len(self.rock_on_keypoints_history) < 2:
            return 0.0
        
        start_keypoints = self.rock_on_keypoints_history[0]
        end_keypoints = self.rock_on_keypoints_history[-1]
        
        # Calculate movement for each keypoint
        thumb_dx = end_keypoints['thumb'][0] - start_keypoints['thumb'][0]
        thumb_dy = end_keypoints['thumb'][1] - start_keypoints['thumb'][1]
        
        index_dx = end_keypoints['index'][0] - start_keypoints['index'][0]
        index_dy = end_keypoints['index'][1] - start_keypoints['index'][1]
        
        pinky_dx = end_keypoints['pinky'][0] - start_keypoints['pinky'][0]
        pinky_dy = end_keypoints['pinky'][1] - start_keypoints['pinky'][1]
        
        # Check if all points moved in same X direction
        x_consistent = (thumb_dx * index_dx > 0) and (index_dx * pinky_dx > 0) and (thumb_dx * pinky_dx > 0)
        
        # Check if all points moved in same Y direction
        y_consistent = (thumb_dy * index_dy > 0) and (index_dy * pinky_dy > 0) and (thumb_dy * pinky_dy > 0)
        
        # Award bonus if consistent
        consistency_score = 0.0
        if x_consistent and abs(thumb_dx) > 0.01:  # X direction consistent
            consistency_score += 0.05
        if y_consistent and abs(thumb_dy) > 0.01:  # Y direction consistent
            consistency_score += 0.05
        
        if consistency_score > 0:
            logger.debug(f"✅ Rock On keypoints moved consistently (bonus: +{consistency_score:.2f})")
        
        return consistency_score
    
    def draw_trajectory(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw hand movement trajectory on the frame.
        
        Args:
            frame: Input frame
            
        Returns:
            np.ndarray: Frame with trajectory drawn
        """
        if len(self.position_history) < 2:
            return frame
        
        h, w = frame.shape[:2]
        
        # Draw main trajectory line (center)
        for i in range(1, len(self.position_history)):
            prev_pos = self.position_history[i-1]
            curr_pos = self.position_history[i]
            
            # Convert normalized coordinates to pixel coordinates
            prev_point = (int(prev_pos[0] * w), int(prev_pos[1] * h))
            curr_point = (int(curr_pos[0] * w), int(curr_pos[1] * h))
            
            # Draw line with fading effect
            alpha = i / len(self.position_history)
            color = (0, int(255 * alpha), int(255 * (1 - alpha)))
            thickness = max(1, int(3 * alpha))
            
            cv2.line(frame, prev_point, curr_point, color, thickness)
        
        # Draw Rock On keypoints trajectories if available
        if len(self.rock_on_keypoints_history) >= 2:
            # Thumb trajectory (Red)
            for i in range(1, len(self.rock_on_keypoints_history)):
                prev_kp = self.rock_on_keypoints_history[i-1]
                curr_kp = self.rock_on_keypoints_history[i]
                
                prev_thumb = (int(prev_kp['thumb'][0] * w), int(prev_kp['thumb'][1] * h))
                curr_thumb = (int(curr_kp['thumb'][0] * w), int(curr_kp['thumb'][1] * h))
                
                alpha = i / len(self.rock_on_keypoints_history)
                cv2.line(frame, prev_thumb, curr_thumb, (0, 0, int(255 * alpha)), 2)
            
            # Index trajectory (Green)
            for i in range(1, len(self.rock_on_keypoints_history)):
                prev_kp = self.rock_on_keypoints_history[i-1]
                curr_kp = self.rock_on_keypoints_history[i]
                
                prev_index = (int(prev_kp['index'][0] * w), int(prev_kp['index'][1] * h))
                curr_index = (int(curr_kp['index'][0] * w), int(curr_kp['index'][1] * h))
                
                alpha = i / len(self.rock_on_keypoints_history)
                cv2.line(frame, prev_index, curr_index, (0, int(255 * alpha), 0), 2)
            
            # Pinky trajectory (Blue)
            for i in range(1, len(self.rock_on_keypoints_history)):
                prev_kp = self.rock_on_keypoints_history[i-1]
                curr_kp = self.rock_on_keypoints_history[i]
                
                prev_pinky = (int(prev_kp['pinky'][0] * w), int(prev_kp['pinky'][1] * h))
                curr_pinky = (int(curr_kp['pinky'][0] * w), int(curr_kp['pinky'][1] * h))
                
                alpha = i / len(self.rock_on_keypoints_history)
                cv2.line(frame, prev_pinky, curr_pinky, (int(255 * alpha), 0, 0), 2)
            
            # Draw current keypoints
            if self.rock_on_keypoints_history:
                curr_kp = self.rock_on_keypoints_history[-1]
                thumb_pt = (int(curr_kp['thumb'][0] * w), int(curr_kp['thumb'][1] * h))
                index_pt = (int(curr_kp['index'][0] * w), int(curr_kp['index'][1] * h))
                pinky_pt = (int(curr_kp['pinky'][0] * w), int(curr_kp['pinky'][1] * h))
                
                cv2.circle(frame, thumb_pt, 6, (0, 0, 255), -1)  # Red
                cv2.circle(frame, index_pt, 6, (0, 255, 0), -1)  # Green
                cv2.circle(frame, pinky_pt, 6, (255, 0, 0), -1)  # Blue
        
        # Draw current position
        if self.position_history:
            curr_pos = self.position_history[-1]
            curr_point = (int(curr_pos[0] * w), int(curr_pos[1] * h))
            cv2.circle(frame, curr_point, 8, (0, 255, 0), -1)
        
        return frame
    
    def reset(self):
        """Reset the gesture recognizer state."""
        self.position_history.clear()
        self.rock_on_keypoints_history.clear()
        self.frame_count = 0
        self.last_gesture_frame = 0
        logger.debug("Dynamic gesture recognizer reset")
    
    def close(self):
        """Release resources."""
        self.hands.close()
        logger.info("Dynamic gesture recognizer closed")


def test_dynamic_gestures():
    """Test function for dynamic gesture recognition."""
    import sys
    sys.path.append('..')
    from input.camera_stream import CameraStream
    from recognition.static_gestures import StaticGestureRecognizer
    
    logger.info("Testing dynamic gesture recognition...")
    
    recognizer = DynamicGestureRecognizer()
    static_recognizer = StaticGestureRecognizer()
    
    with CameraStream() as camera:
        logger.info("Camera started. Swipe your hand in any direction. Press 'q' to quit.")
        
        while True:
            success, frame = camera.read_frame()
            
            if not success:
                break
            
            # Detect dynamic gesture
            gesture, confidence, landmarks = recognizer.detect_gesture(frame)
            
            # Draw trajectory
            frame = recognizer.draw_trajectory(frame)
            
            # Draw landmarks
            if landmarks:
                frame = static_recognizer.draw_landmarks(frame, landmarks)
            
            # Display gesture name
            if gesture:
                text = f"{gesture.upper().replace('_', ' ')} ({confidence:.2f})"
                cv2.putText(frame, text, (10, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            else:
                cv2.putText(frame, "Swipe to detect gesture", (10, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            
            # Display instructions
            cv2.putText(frame, "Press 'q' to quit", (10, frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            if camera.display_frame(frame):
                break
    
    recognizer.close()
    static_recognizer.close()
    logger.info("Test completed")


if __name__ == "__main__":
    test_dynamic_gestures()
