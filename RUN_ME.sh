#!/bin/bash

# ==============================================================================
# RUN ME: Complete Setup and Run Script
# ==============================================================================
# This script will set up and run the Gesture OS Control application
# Just execute: chmod +x RUN_ME.sh && ./RUN_ME.sh
# ==============================================================================

set -e

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║      Gesture OS Control - Automated Setup & Run           ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

# Navigate to project directory
cd "$(dirname "$0")"

echo "📁 Project directory: $(pwd)"
echo ""

# Step 1: Check UV installation
echo "🔍 Step 1: Checking UV package manager..."
if ! command -v uv &> /dev/null; then
    echo "❌ UV not found. Installing..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
    echo "✅ UV installed successfully"
else
    echo "✅ UV already installed"
fi
echo ""

# Step 2: Check Python
echo "🔍 Step 2: Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.9+"
    echo "   Download from: https://www.python.org/downloads/"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✅ $PYTHON_VERSION detected"
echo ""

# Step 3: Create/Update virtual environment
echo "🔧 Step 3: Setting up virtual environment..."
if [ -d ".venv" ]; then
    echo "📦 Removing old virtual environment..."
    rm -rf .venv
fi
echo "📦 Creating virtual environment with Python 3.9..."
uv venv --python python3.9
echo "✅ Virtual environment created"
echo ""

# Step 4: Activate virtual environment
echo "🔧 Step 4: Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Step 5: Install project from pyproject.toml
echo "📦 Step 5: Installing project dependencies from pyproject.toml..."

# Detect OS and install appropriate extras
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "🍎 Detected macOS - installing with macOS extras..."
    uv pip install -e ".[macos]"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "🪟 Detected Windows - installing with Windows extras..."
    uv pip install -e ".[windows]"
else
    echo "🐧 Detected Linux/Other - installing base dependencies..."
    uv pip install -e .
fi
echo "✅ Dependencies installed from pyproject.toml"
echo ""

# Step 6: Create logs directory
echo "📁 Step 6: Creating logs directory..."
mkdir -p logs
echo "✅ Logs directory ready"
echo ""

# Step 7: Check camera permissions
echo "📷 Step 7: Camera & Permissions Check"
echo ""
echo "⚠️  IMPORTANT: Grant these permissions when prompted:"
echo ""
echo "   1. 📷 Camera Access"
echo "      → Click 'Allow' when macOS asks for camera permission"
echo ""
echo "   2. 🔐 Accessibility Access (REQUIRED for OS control)"
echo "      → Open: System Preferences → Security & Privacy → Privacy → Accessibility"
echo "      → Click the lock icon and enter your password"
echo "      → Click '+' and add Terminal (or your IDE)"
echo "      → Check the box next to it"
echo ""
echo ""
echo "   Without Accessibility permission, gestures will be detected"
echo "   but OS actions (minimize, maximize, etc.) will NOT work."
echo ""
read -p "Press ENTER when you're ready to continue..." 

# Step 8: Run the application
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              Starting Gesture OS Control                  ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""
echo "📋 Quick Controls:"
echo "   q or ESC  → Quit application"
echo "   r         → Reload configuration"
echo "   d         → Toggle debug overlay"
echo "   h         → Show help"
echo ""
echo "🖐️  Available Gestures:"
echo "   Open Palm    → Maximize window"
echo "   Fist         → Minimize window"
echo "   Peace Sign   → Restore window"
echo "   Thumbs Up    → Next tab"
echo "   Swipe Left   → Left desktop"
echo "   Swipe Right  → Right desktop"
echo "   Swipe Up     → Mission Control"
echo "   Swipe Down   → Show desktop"
echo ""
echo "🚀 Launching application..."
echo ""

python main.py

# Cleanup message
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║            Application Closed                              ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""
echo "💡 To run again:"
echo "   ./RUN_ME.sh"
echo ""
echo "   Or manually:"
echo "   source .venv/bin/activate"
echo "   python main.py"
echo ""
