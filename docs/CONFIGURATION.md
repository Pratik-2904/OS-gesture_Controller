# Configuration Guide

This guide explains how to customize the Gesture OS Control application through the `config/gestures.json` file.

## Configuration File Structure

```json
{
  "description": "Gesture to OS Action Mapping Configuration",
  "version": "1.0.0",
  "gestures": { ... },
  "settings": { ... }
}
```

## Gestures Section

Each gesture has the following properties:

```json
"gesture_name": {
  "action": "action_to_execute",
  "description": "Human-readable description",
  "confidence_threshold": 0.7,
  "dynamic": false
}
```

### Properties

- **action**: The OS action to trigger (see Available Actions below)
- **description**: Text description shown in help and logs
- **confidence_threshold**: Minimum confidence (0.0-1.0) to trigger action
- **dynamic**: `true` for movement-based gestures, `false` for static poses

### Available Static Gestures

Detected automatically by the system:

- `open_palm` - All fingers extended
- `fist` - All fingers closed
- `peace_sign` - Index and middle fingers extended (V sign)
- `thumbs_up` - Thumb pointing up
- `thumbs_down` - Thumb pointing down
- `pointing` - Only index finger extended

### Available Dynamic Gestures

Detected through hand movement:

- `swipe_left` - Hand moves left
- `swipe_right` - Hand moves right
- `swipe_up` - Hand moves up
- `swipe_down` - Hand moves down

### Available Actions

#### Window Management
- `minimize_window` - Minimize active window
- `maximize_window` - Maximize/fullscreen active window
- `restore_window` - Restore window to normal size

#### Navigation
- `switch_tab_next` - Switch to next tab
- `switch_tab_prev` - Switch to previous tab
- `switch_desktop_left` - Switch to left virtual desktop
- `switch_desktop_right` - Switch to right virtual desktop

#### System
- `mission_control` - Show Mission Control (macOS) or Task View (Windows)
- `show_desktop` - Show desktop / minimize all windows

## Settings Section

```json
"settings": {
  "gesture_cooldown_ms": 1000,
  "detection_fps": 30,
  "camera_index": 0,
  "mirror_camera": true,
  "show_debug_overlay": true
}
```

### Settings Properties

- **gesture_cooldown_ms** (integer)
  - Milliseconds to wait between gesture triggers
  - Prevents accidental repeated actions
  - Recommended: 800-1500ms
  - Default: 1000

- **detection_fps** (integer)
  - Target frames per second for detection
  - Higher = more responsive, more CPU usage
  - Recommended: 20-30fps
  - Default: 30

- **camera_index** (integer)
  - Camera device index to use
  - 0 = default camera
  - Try 1, 2, etc. if default doesn't work
  - Default: 0

- **mirror_camera** (boolean)
  - Mirror camera feed horizontally
  - `true` = more intuitive (mirror mode)
  - `false` = actual camera view
  - Default: true

- **show_debug_overlay** (boolean)
  - Show detection info on screen
  - Displays gestures, confidence, landmarks
  - Can be toggled with 'd' key while running
  - Default: true

- **post_swipe_cooldown_sec** (float) - NEW!
  - Seconds to wait after a swipe before accepting new ready gesture
  - Prevents accidental rapid-fire swipes
  - Shows orange countdown timer during cooldown
  - Recommended: 0.5-3.0 seconds
  - Default: 1.5

- **ready_gesture_min_hold_sec** (float) - NEW!
  - Minimum seconds to hold ready gesture before activation
  - Ensures deliberate user intent
  - Recommended: 0.2-0.5 seconds
  - Default: 0.3

## Example Configurations

### Minimal Configuration

For simple window management only:

```json
{
  "gestures": {
    "open_palm": {
      "action": "maximize_window",
      "confidence_threshold": 0.8
    },
    "fist": {
      "action": "minimize_window",
      "confidence_threshold": 0.8
    }
  },
  "settings": {
    "gesture_cooldown_ms": 1000,
    "camera_index": 0
  }
}
```

### Power User Configuration

For advanced desktop control:

```json
{
  "gestures": {
    "open_palm": {
      "action": "maximize_window",
      "description": "Maximize window",
      "confidence_threshold": 0.75
    },
    "fist": {
      "action": "minimize_window",
      "description": "Minimize window",
      "confidence_threshold": 0.75
    },
    "peace_sign": {
      "action": "restore_window",
      "description": "Restore window size",
      "confidence_threshold": 0.7
    },
    "thumbs_up": {
      "action": "switch_tab_next",
      "description": "Next tab",
      "confidence_threshold": 0.7
    },
    "thumbs_down": {
      "action": "switch_tab_prev",
      "description": "Previous tab",
      "confidence_threshold": 0.7
    },
    "swipe_left": {
      "action": "switch_desktop_left",
      "description": "Left desktop",
      "confidence_threshold": 0.6,
      "dynamic": true
    },
    "swipe_right": {
      "action": "switch_desktop_right",
      "description": "Right desktop",
      "confidence_threshold": 0.6,
      "dynamic": true
    },
    "swipe_up": {
      "action": "mission_control",
      "description": "Mission Control",
      "confidence_threshold": 0.6,
      "dynamic": true
    },
    "swipe_down": {
      "action": "show_desktop",
      "description": "Show desktop",
      "confidence_threshold": 0.6,
      "dynamic": true
    }
  },
  "settings": {
    "gesture_cooldown_ms": 800,
    "detection_fps": 30,
    "camera_index": 0,
    "mirror_camera": true,
    "show_debug_overlay": true
  }
}
```

### Performance-Optimized Configuration

For slower systems:

```json
{
  "gestures": {
    "open_palm": {
      "action": "maximize_window",
      "confidence_threshold": 0.65
    },
    "fist": {
      "action": "minimize_window",
      "confidence_threshold": 0.65
    }
  },
  "settings": {
    "gesture_cooldown_ms": 1200,
    "detection_fps": 20,
    "camera_index": 0,
    "mirror_camera": true,
    "show_debug_overlay": false
  }
}
```

## Adjusting Confidence Thresholds

### Too Sensitive (False Positives)
- **Problem**: Actions trigger unintentionally
- **Solution**: Increase `confidence_threshold` to 0.8-0.9
- **Trade-off**: Gestures need to be more precise

### Not Sensitive Enough (Missed Detections)
- **Problem**: Gestures aren't recognized
- **Solution**: Decrease `confidence_threshold` to 0.5-0.6
- **Trade-off**: More false positives

### Optimal Values
- Static gestures: 0.7-0.8
- Dynamic gestures: 0.6-0.7
- Adjust based on lighting and camera quality

## Tips for Best Performance

### Lighting
- Good lighting improves detection accuracy
- Avoid backlighting (light behind you)
- Face a light source for best results

### Camera Position
- Position camera at eye level or slightly above
- Keep hand between camera and body
- Maintain 1-3 feet distance from camera

### Gesture Technique
- Make gestures clear and deliberate
- Hold static gestures for ~0.5 seconds
- Make dynamic gestures swift and confident
- Avoid partial gestures

### Environment
- Plain background works best
- Avoid cluttered backgrounds
- Keep other hands/objects out of frame

## Troubleshooting

### Gestures Not Triggering

1. Check confidence threshold:
   - Lower threshold in config
   - Watch debug overlay for confidence values

2. Check cooldown:
   - May be too long
   - Reduce `gesture_cooldown_ms`

3. Verify gesture detection:
   - Run test scripts to see if gesture is recognized
   - Check logs for detection info

### Wrong Actions Triggered

1. Increase confidence threshold
2. Adjust cooldown time
3. Make gestures more distinct
4. Check for gesture conflicts

### Performance Issues

1. Reduce `detection_fps`
2. Disable `show_debug_overlay`
3. Close other camera-using apps
4. Use simpler gestures (fewer)

## Reloading Configuration

### While Running
- Press `r` key to reload config without restarting

### From Command Line
```bash
# Restart application
python main.py
```

### Verify Configuration
```bash
# Test configuration loading
python mapping/gesture_mapper.py
```

## Advanced: Custom Actions

Future support will allow custom action scripts:

```json
"custom_gesture": {
  "action": "custom_script",
  "script": "path/to/script.sh",
  "confidence_threshold": 0.7
}
```

## Backup Your Configuration

Before making changes:

```bash
# macOS/Linux
cp config/gestures.json config/gestures.backup.json

# Windows
copy config\gestures.json config\gestures.backup.json
```

## Reset to Default

If configuration gets corrupted:

1. Delete `config/gestures.json`
2. Restart application
3. Default config will be created automatically

Or restore from repository:
```bash
git checkout config/gestures.json
```
