# macOS Permissions & Setup Guide

## 🔐 Required Permissions

For gesture OS control to work on macOS, you need to grant **Accessibility permissions** and configure **Mission Control keyboard shortcuts**.

---

## ✅ Step 1: Grant Accessibility Permission

PyAutoGUI requires Accessibility permission to send keyboard shortcuts to the system.

### Option A: Using Terminal

1. Open **System Settings** (or **System Preferences** on older macOS)
2. Go to **Privacy & Security** → **Accessibility**
3. Click the **lock icon** 🔒 and enter your password
4. Click the **+** button
5. Navigate to `/Applications/Utilities/` and select **Terminal**
6. Check the box next to **Terminal** to enable it

### Option B: Using your IDE (VSCode/PyCharm/etc.)

If you're running the app from an IDE:

1. Open **System Settings** → **Privacy & Security** → **Accessibility**
2. Click the **lock icon** 🔒 and enter your password
3. Click the **+** button
4. Navigate to `/Applications/` and select your IDE (e.g., **Visual Studio Code**, **PyCharm**)
5. Check the box next to your IDE to enable it

---

## ⌨️ Step 2: Configure Mission Control Keyboard Shortcuts

Desktop switching requires Mission Control keyboard shortcuts to be enabled.

### Enable Desktop Switching:

1. Open **System Settings** (or **System Preferences**)
2. Go to **Keyboard** → **Keyboard Shortcuts**
3. Select **Mission Control** from the left sidebar
4. Enable these shortcuts:
   - ✅ **Move left a space**: `^ Control + ←` (Left Arrow)
   - ✅ **Move right a space**: `^ Control + →` (Right Arrow)
   - ✅ **Mission Control**: `^ Control + ↑` (Up Arrow)
   - ✅ **Application windows**: `^ Control + ↓` (Down Arrow)

### Current Shortcuts Used by the App:

| Gesture | Action | Keyboard Shortcut |
|---------|--------|-------------------|
| Rock On 🤟 + Swipe Left | Switch to left desktop | `Ctrl + ←` |
| Rock On 🤟 + Swipe Right | Switch to right desktop | `Ctrl + →` |
| Rock On 🤟 + Swipe Up | Mission Control | `Ctrl + ↑` |
| Rock On 🤟 + Swipe Down | Show Desktop | `F11` |

---

## 🖥️ Step 3: Create Multiple Desktops (Spaces)

You need at least 2 desktop spaces for desktop switching to work.

### Create Additional Desktops:

1. Open **Mission Control** (swipe up with 4 fingers, or press `F3`, or `Ctrl + ↑`)
2. Move your cursor to the **top of the screen**
3. Click the **+** button that appears in the top-right corner
4. Create at least 2-3 desktop spaces

### Verify Desktop Switching:

Test manually with your keyboard:
- Press `Ctrl + →` to move to the right desktop
- Press `Ctrl + ←` to move to the left desktop
- If these work, the gesture app will work too!

---

## 🧪 Step 4: Test Keyboard Shortcuts Manually

Before using gestures, test that the keyboard shortcuts work:

1. **Open a window** (any app)
2. **Create multiple desktops** (see Step 3)
3. **Test shortcuts**:
   - `Ctrl + ←` → Should switch to left desktop
   - `Ctrl + →` → Should switch to right desktop
   - `Ctrl + ↑` → Should show Mission Control
   - `F11` → Should show Desktop

If any of these don't work, the gesture controls won't work either!

---

## 🚨 Troubleshooting

### Issue: "Actions execute but nothing happens"

**Cause**: Accessibility permission not granted, or Mission Control shortcuts not configured.

**Solution**:
1. ✅ Grant Accessibility permission (Step 1)
2. ✅ Enable Mission Control shortcuts (Step 2)
3. ✅ Create multiple desktops (Step 3)
4. ✅ Test shortcuts manually (Step 4)

### Issue: "Desktop switching doesn't work"

**Possible Causes**:
1. ❌ Only 1 desktop exists → Create more desktops
2. ❌ Keyboard shortcuts disabled → Enable in System Settings
3. ❌ Accessibility permission not granted → Grant to Terminal/IDE

### Issue: "Permission popup doesn't appear"

If macOS doesn't show the permission popup:
1. Open Terminal
2. Run: `tccutil reset Accessibility`
3. Restart the gesture app
4. The popup should appear

---

## 📝 Quick Checklist

Before running the gesture control app:

- [ ] Accessibility permission granted to Terminal or IDE
- [ ] Mission Control keyboard shortcuts enabled
  - [ ] Move left a space: `Ctrl + ←`
  - [ ] Move right a space: `Ctrl + →`
  - [ ] Mission Control: `Ctrl + ↑`
- [ ] At least 2 desktop spaces created
- [ ] Tested keyboard shortcuts manually - they work!
- [ ] Camera permission granted (will be prompted on first run)

---

## ✨ Once Everything is Set Up:

Run the app:
```bash
./RUN_ME.sh
```

Or manually:
```bash
source .venv/bin/activate
python main.py
```

**Test the swipe gestures:**
1. 🤟 Make Rock On gesture (thumb + index + pinky extended)
2. Wait for "READY" message
3. Swipe left/right/up/down **while holding Rock On**
4. Desktop should switch! 🎉

---

## 🔗 Additional Resources

- [macOS Mission Control User Guide](https://support.apple.com/guide/mac-help/mission-control-mh35798/mac)
- [macOS Keyboard Shortcuts](https://support.apple.com/en-us/HT201236)
- [macOS Privacy & Security](https://support.apple.com/guide/mac-help/change-privacy-security-settings-mh40584/mac)
