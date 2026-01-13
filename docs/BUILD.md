# Network Scanner - How to Build Executable

This guide explains how to create a standalone executable (.exe) for the Network Scanner.

## Quick Build

### Windows
Simply double-click `build.bat` or run in terminal:
```batch
build.bat
```

### Linux/Mac
```bash
chmod +x build.sh
./build.sh
```

## Manual Build Steps

If the automated build doesn't work, follow these steps:

### 1. Install Dependencies
```bash
pip install pyinstaller pillow
```

### 2. Generate Icon (if needed)
```bash
python assets/create_icon.py
```

### 3. Build with PyInstaller
```bash
pyinstaller NetworkScanner.spec --clean
```

### 4. Find Your Executable
The executable will be in:
- **Windows**: `dist/NetworkScanner.exe`
- **Linux/Mac**: `dist/NetworkScanner`

## Build Options

### One-File vs One-Folder
The default configuration creates a single `.exe` file. This is cleaner but:
- Takes a few seconds longer to start (extracts files to temp)
- Larger file size (~15-25 MB)

To create a folder-based distribution (faster startup), modify `NetworkScanner.spec`:
- Change `onefile=True` to `onefile=False`

### Console Window
The default build hides the console window (GUI only). To show console for debugging:
- Change `console=False` to `console=True` in the spec file

### Admin Privileges
The build requests admin privileges automatically (`uac_admin=True`) because:
- ICMP ping requires raw sockets
- Some network operations need elevated permissions

## Troubleshooting

### "Python not found"
Ensure Python is in your system PATH:
```bash
python --version
```

### "Module not found" during build
Install missing modules:
```bash
pip install <module_name>
```

### Executable is too large
The executable includes Python runtime. To reduce size:
1. Use `upx=True` (already enabled)
2. Use virtual environment with only needed packages
3. Add more items to `excludes=[]` in spec file

### Antivirus blocks executable
Some antivirus software flags PyInstaller executables. Solutions:
1. Add exception in antivirus
2. Sign the executable with a code signing certificate
3. Submit for whitelisting with AV vendor

## File Structure After Build

```
Network Scanner/
├── dist/
│   └── NetworkScanner.exe    # The standalone executable
├── build/                     # Build cache (can delete)
├── release/                   # Clean release package
│   ├── NetworkScanner.exe
│   ├── README.md
│   └── icon.ico
└── ...
```

## Distributing

To distribute the scanner:
1. Copy `dist/NetworkScanner.exe` to the target computer
2. Run as Administrator for full functionality
3. No Python installation required on target!
