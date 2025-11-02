#!/usr/bin/env python3
"""
Quick test script to verify macOS keyboard shortcuts work.
This tests if PyAutoGUI can send desktop switching shortcuts.
"""

import pyautogui
import time
import sys

print("🧪 Testing macOS Desktop Switching Shortcuts")
print("=" * 50)
print()

# Give user time to see the message
print("⏳ This script will test desktop switching in 3 seconds...")
print("   Make sure you have multiple desktops created!")
time.sleep(3)

print()
print("1️⃣ Testing: Switch Desktop Right (Ctrl + →)")
try:
    pyautogui.hotkey('ctrl', 'right')
    print("   ✅ Command sent successfully")
    print("   Did your desktop switch to the right? (Y/N)")
except Exception as e:
    print(f"   ❌ Error: {e}")

time.sleep(2)

print()
print("2️⃣ Testing: Switch Desktop Left (Ctrl + ←)")
try:
    pyautogui.hotkey('ctrl', 'left')
    print("   ✅ Command sent successfully")
    print("   Did your desktop switch to the left? (Y/N)")
except Exception as e:
    print(f"   ❌ Error: {e}")

time.sleep(2)

print()
print("3️⃣ Testing: Mission Control (Ctrl + ↑)")
try:
    pyautogui.hotkey('ctrl', 'up')
    print("   ✅ Command sent successfully")
    print("   Did Mission Control open? (Y/N)")
except Exception as e:
    print(f"   ❌ Error: {e}")

time.sleep(2)

print()
print("4️⃣ Testing: Show Desktop (F11)")
try:
    pyautogui.press('f11')
    print("   ✅ Command sent successfully")
    print("   Did desktop show/hide? (Y/N)")
except Exception as e:
    print(f"   ❌ Error: {e}")

print()
print("=" * 50)
print("🏁 Test Complete!")
print()
print("If nothing happened:")
print("  1. Grant Accessibility permission to Terminal")
print("     System Settings → Privacy & Security → Accessibility")
print()
print("  2. Enable Mission Control shortcuts")
print("     System Settings → Keyboard → Keyboard Shortcuts → Mission Control")
print()
print("  3. Create multiple desktop spaces")
print("     Open Mission Control (F3) → Click + at top")
print()
print("See docs/MACOS_PERMISSIONS.md for detailed instructions")
