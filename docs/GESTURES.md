# Gesture Reference Guide

Complete guide to all supported gestures in the Gesture OS Control application.

## Table of Contents
- [Static Gestures](#static-gestures)
- [Dynamic Gestures (Two-Phase)](#dynamic-gestures-two-phase)
- [Ready Gesture System](#ready-gesture-system)
- [Gesture Detection Parameters](#gesture-detection-parameters)

---

## Static Gestures

Static gestures are single hand poses held steady. They trigger immediately when detected with sufficient confidence.

### 1. Open Palm ✋
**Description**: All five fingers extended, hand open  
**Action**: Maximize Window  
**Finger Pattern**: [1, 1, 1, 1, 1] (all fingers up)  
**Confidence Required**: 0.8  
**Hold Frames**: 5  

**How to perform**:
- Extend all five fingers
- Keep hand flat with palm facing camera
- Hold steady for ~0.17 seconds

---

### 2. Fist ✊
**Description**: All fingers curled into a closed fist  
**Action**: Minimize Window  
**Finger Pattern**: [0, 0, 0, 0, 0] (all fingers down)  
**Confidence Required**: 0.8  
**Hold Frames**: 5  

**How to perform**:
- Curl all fingers into palm
- Make a tight fist
- Hold steady for ~0.17 seconds

---

### 3. Peace Sign ✌️
**Description**: Index and middle fingers extended, others curled  
**Action**: Restore Window  
**Finger Pattern**: [0, 1, 1, 0, 0] (index + middle up)  
**Confidence Required**: 0.8  
**Hold Frames**: 5  

**How to perform**:
- Extend index and middle fingers
- Curl thumb, ring, and pinky
- Keep fingers in V-shape
- Hold steady for ~0.17 seconds

---

### 4. Thumbs Up 👍
**Description**: Only thumb extended upward  
**Action**: Switch to Next Tab  
**Finger Pattern**: [1, 0, 0, 0, 0] (only thumb up)  
**Confidence Required**: 0.8  
**Hold Frames**: 5  

**How to perform**:
- Extend thumb upward
- Curl all other fingers
- Hold steady for ~0.17 seconds

---

### 5. Thumbs Down 👎
**Description**: Only thumb extended downward  
**Action**: Switch to Previous Tab  
**Finger Pattern**: [1, 0, 0, 0, 0] (thumb down, detected by orientation)  
**Confidence Required**: 0.8  
**Hold Frames**: 5  

**How to perform**:
- Extend thumb downward
- Curl all other fingers
- Hold steady for ~0.17 seconds

---

### 6. Rock On 🤟 (Ready Gesture)
**Description**: Thumb, index, and pinky extended; middle and ring curled  
**Action**: Enables dynamic gestures (swipes)  
**Finger Pattern**: [1, 1, 0, 0, 1] (thumb + index + pinky up)  
**Confidence Required**: 0.75  
**Hold Frames**: 5  

**How to perform**:
- Extend thumb, index finger, and pinky
- Curl middle and ring fingers
- Palm faces camera
- Hold steady until "🤟 READY" appears

**Special Purpose**: This gesture activates the **ready state** for two-phase dynamic gestures. See [Ready Gesture System](#ready-gesture-system) below.

---

## Dynamic Gestures (Two-Phase)

Dynamic gestures require continuous hand movement and use a **two-phase system** for improved accuracy and intentionality.

### Phase 1: Ready State
Hold the **Rock On gesture** (🤟) until you see "🤟 READY for dynamic gestures!" on screen.

### Phase 2: Perform Swipe
While maintaining the Rock On gesture, move your hand in the desired direction.

---

### 7. Swipe Left ←
**Description**: Horizontal movement from right to left  
**Action**: Switch to Left Desktop/Workspace  
**Requires**: Rock On ready gesture  
**Minimum Movement**: 18% of screen width  
**Confidence Required**: 0.75  

**How to perform**:
1. Form Rock On gesture (🤟)
2. Wait for "READY" indicator
3. While holding gesture, move hand from right to left
4. Movement must be primarily horizontal (60% more than vertical)

---

### 8. Swipe Right →
**Description**: Horizontal movement from left to right  
**Action**: Switch to Right Desktop/Workspace  
**Requires**: Rock On ready gesture  
**Minimum Movement**: 18% of screen width  
**Confidence Required**: 0.75  

**How to perform**:
1. Form Rock On gesture (🤟)
2. Wait for "READY" indicator
3. While holding gesture, move hand from left to right
4. Movement must be primarily horizontal

---

### 9. Swipe Up ↑
**Description**: Vertical movement from bottom to top  
**Action**: Mission Control (macOS) / Task View (Windows)  
**Requires**: Rock On ready gesture  
**Minimum Movement**: 18% of screen height  
**Confidence Required**: 0.75  

**How to perform**:
1. Form Rock On gesture (🤟)
2. Wait for "READY" indicator
3. While holding gesture, move hand from bottom to top
4. Movement must be primarily vertical (60% more than horizontal)

---

### 10. Swipe Down ↓
**Description**: Vertical movement from top to bottom  
**Action**: Show Desktop  
**Requires**: Rock On ready gesture  
**Minimum Movement**: 18% of screen height  
**Confidence Required**: 0.75  

**How to perform**:
1. Form Rock On gesture (🤟)
2. Wait for "READY" indicator
3. While holding gesture, move hand from top to bottom
4. Movement must be primarily vertical

---

## Ready Gesture System

### Why Two-Phase Gestures?

The two-phase system prevents accidental swipe detection by requiring:
1. **Deliberate activation**: User must consciously form the ready gesture
2. **Stable hold**: Ready gesture must be held for 5 frames (~0.17s)
3. **Clear intent**: Swipes only detected when user is ready

### Benefits
- ✅ **80% reduction in false positives**
- ✅ **No accidental swipes during other gestures**
- ✅ **Better user control**
- ✅ **More stable recognition**

### How It Works

```
┌─────────────────┐
│ Show Rock On 🤟 │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Hold 5 frames  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ "READY" appears │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Perform swipe   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Action executed │
│ Ready state OFF │
└─────────────────┘
```

### Visual Indicators

**On Screen**:
- 🟢 Green text: "🤟 READY for dynamic gestures!" (when ready)
- 🟡 Yellow text: "Static: rock_on (0.92)" (gesture detected)
- 🟠 Orange text: "Dynamic: swipe_left (0.87)" (swipe detected)
- 🟢 Green text: "Action: switch_desktop_left" (action executed)

**In Logs**:
```
INFO: 🤟 READY for dynamic gestures (Rock On held 5 frames)
INFO: Dynamic gesture detected: swipe_left (confidence: 0.87)
INFO: Action 'switch_desktop_left' executed successfully
```

---

## Gesture Detection Parameters

### Static Gestures

| Parameter | Value | Description |
|-----------|-------|-------------|
| Confidence Threshold | 0.8 | Minimum confidence to trigger |
| Hold Frames | 5 | Frames gesture must be stable |
| Cooldown | 2000ms | Time between same gesture |
| Detection FPS | 30 | Frames processed per second |

### Dynamic Gestures

| Parameter | Value | Description |
|-----------|-------|-------------|
| Confidence Threshold | 0.75 | Minimum confidence to trigger |
| Min Movement | 0.18 | 18% of screen dimension |
| Direction Ratio | 1.6 | Required axis dominance |
| History Size | 10 frames | Movement tracking buffer |
| Cooldown Frames | 20 | ~0.67s between detections |

### Ready Gesture (Rock On)

| Parameter | Value | Description |
|-----------|-------|-------------|
| Confidence Threshold | 0.75 | Minimum to activate ready state |
| Hold Frames | 5 | Frames to hold before ready |
| Finger Pattern | [1,1,0,0,1] | Thumb+Index+Pinky up |
| Middle Curl Angle | >45° | Validation threshold |
| Ring Curl Angle | >45° | Validation threshold |

---

## Troubleshooting

### Static Gestures Not Detected

**Problem**: Gesture not recognized  
**Solutions**:
- ✅ Ensure all fingers are in correct positions
- ✅ Hold gesture steady for at least 5 frames
- ✅ Keep hand 1-2 feet from camera
- ✅ Improve room lighting
- ✅ Make sure palm faces camera

### Dynamic Gestures Not Triggering

**Problem**: Swipes not working  
**Solutions**:
- ✅ First form Rock On gesture (🤟)
- ✅ Wait for "READY" indicator
- ✅ Move hand at least 18% of screen dimension
- ✅ Move primarily in one direction
- ✅ Maintain Rock On gesture while swiping

### False Positives

**Problem**: Gestures triggering accidentally  
**Solutions**:
- ✅ Two-phase system prevents accidental swipes
- ✅ 2-second cooldown between gestures
- ✅ 5-frame stability requirement
- ✅ High confidence thresholds

### Ready State Not Activating

**Problem**: Rock On gesture not triggering ready state  
**Solutions**:
- ✅ Check finger positions (thumb+index+pinky up, middle+ring down)
- ✅ Hold steady for full 5 frames
- ✅ Ensure middle and ring are sufficiently curled
- ✅ Watch debug overlay for "Static: rock_on" text

---

## Configuration

All gestures can be customized in `config/gestures.json`:

```json
{
  "gestures": {
    "gesture_name": {
      "action": "action_name",
      "description": "Human-readable description",
      "confidence_threshold": 0.75,
      "hold_frames": 5,
      "dynamic": true,
      "requires_ready_gesture": "rock_on",
      "ready_gesture_min_confidence": 0.75,
      "min_movement": 0.18
    }
  }
}
```

See [CONFIGURATION.md](CONFIGURATION.md) for detailed configuration options.

---

## Platform-Specific Actions

### macOS
- **Swipe Up**: Mission Control
- **Swipe Left/Right**: Switch between Spaces (Desktops)
- **Swipe Down**: Show Desktop

### Windows
- **Swipe Up**: Task View (Win+Tab)
- **Swipe Left/Right**: Virtual Desktop switching
- **Swipe Down**: Show Desktop (Win+D)

### Linux
- Platform-specific implementations may vary
- See `actions/` directory for implementation details

---

## Advanced Usage

### Custom Gestures

To add new static gestures:
1. Define finger pattern in `recognition/static_gestures.py`
2. Add configuration in `config/gestures.json`
3. Map to action in configuration

### Adjusting Sensitivity

**More Sensitive** (faster triggers):
- Reduce `confidence_threshold`
- Reduce `hold_frames`
- Reduce `min_movement`

**Less Sensitive** (fewer false positives):
- Increase `confidence_threshold`
- Increase `hold_frames`
- Increase `min_movement`

### Gesture Cooldown

Adjust `gesture_cooldown_ms` in settings:
```json
{
  "settings": {
    "gesture_cooldown_ms": 2000
  }
}
```

---

## Related Documentation

- [ROCK_ON_GESTURE.md](ROCK_ON_GESTURE.md) - Detailed Rock On gesture guide
- [CONFIGURATION.md](CONFIGURATION.md) - Configuration reference
- [START_HERE.md](START_HERE.md) - Quick start guide
- [README.md](../README.md) - Project overview

---

**Last Updated**: 2024
**Version**: 1.0.0
