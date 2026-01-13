#!/bin/bash
# ========================================
# Network Scanner - Build Script (Linux/Mac)
# Creates standalone executable
# ========================================

echo ""
echo "=========================================="
echo " NETWORK SCANNER - BUILD SCRIPT"
echo "=========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.7+ and try again"
    exit 1
fi

# Check/Install PyInstaller
echo "Checking PyInstaller..."
if ! pip show pyinstaller &> /dev/null; then
    echo "Installing PyInstaller..."
    pip install pyinstaller
fi

# Create assets and icon if not exists
if [ ! -f "assets/icon.ico" ]; then
    echo "Generating application icon..."
    pip install pillow
    python3 assets/create_icon.py
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist

# Build the executable
echo ""
echo "Building executable..."
echo ""
pyinstaller NetworkScanner.spec --clean

# Check if build was successful
if [ -f "dist/NetworkScanner" ]; then
    echo ""
    echo "=========================================="
    echo " BUILD SUCCESSFUL!"
    echo "=========================================="
    echo ""
    echo "Executable created at: dist/NetworkScanner"
    echo ""
    
    # Create output folder with organized structure
    mkdir -p release
    cp dist/NetworkScanner release/
    cp README.md release/
    cp assets/icon.ico release/ 2>/dev/null || true
    
    echo "Release package created in: release/"
    echo ""
else
    echo ""
    echo "ERROR: Build failed!"
    echo "Check the error messages above."
    echo ""
fi
