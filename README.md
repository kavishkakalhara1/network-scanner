# Advanced Network Scanner for Windows

A powerful Python-based network scanner with both command-line and graphical interfaces, designed specifically for Windows systems.

![Network Scanner](assets/icon.ico)

## 🚀 Quick Start - Standalone Executable

**For users who just want to run the scanner:**

1. Download `NetworkScanner.exe` from the `release/` folder
2. Right-click → **Run as Administrator** (recommended)
3. Start scanning!

No Python installation required!

## 📁 Project Structure

```
Network Scanner/
├── 📁 release/                    # Ready-to-use package
│   ├── NetworkScanner.exe         # Standalone executable
│   ├── README.md                  # Documentation
│   └── icon.ico                   # Application icon
├── 📁 dist/                       # PyInstaller output
│   └── NetworkScanner.exe         # Built executable
├── 📁 assets/                     # Resources
│   ├── icon.ico                   # Application icon
│   └── create_icon.py             # Icon generator
├── 📁 docs/                       # Documentation
│   └── BUILD.md                   # Build instructions
├── 📁 src/                        # Source package
│   └── __init__.py                # Package init
├── 📁 .vscode/                    # VS Code configuration
│   ├── launch.json                # Debug configurations
│   └── tasks.json                 # Build tasks
├── network_scanner.py             # Core scanner (CLI)
├── scanner_gui.py                 # GUI application
├── NetworkScanner.spec            # PyInstaller spec
├── build.bat                      # Windows build script
├── build.sh                       # Linux/Mac build script
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## Features

### Core Scanning Capabilities
- **Host Discovery**: Multiple methods including ICMP ping, TCP ping, and ARP scanning
- **Port Scanning**: TCP Connect scan and UDP scan support
- **Service Detection**: Automatic identification of common services
- **Banner Grabbing**: Retrieves service banners for additional information
- **OS Fingerprinting**: Guesses operating system based on TTL and open ports

### Advanced Features
- **Multi-threaded scanning**: Fast scanning using configurable thread pools
- **Network range support**: Scan entire subnets using CIDR notation
- **Flexible port specification**: Preset port lists or custom port ranges
- **Export capabilities**: Save results to JSON or CSV format
- **GUI Interface**: User-friendly graphical interface available

## Requirements

### For Running the Executable (Easiest)
- Windows 10/11 operating system
- Administrator privileges recommended

### For Running from Source
- Python 3.7 or higher
- Windows operating system
- Administrator privileges recommended (for ICMP and some advanced features)

### For Building the Executable
- Python 3.7+ with pip
- PyInstaller (`pip install pyinstaller`)
- Pillow for icon generation (`pip install pillow`)

## Installation

### Option 1: Use Pre-built Executable (Recommended)
1. Navigate to the `release/` folder
2. Copy `NetworkScanner.exe` to your desired location
3. Run as Administrator

### Option 2: Run from Source
1. Clone or download this repository
2. No external dependencies required - uses Python standard library only!

```bash
cd "Network Scanner"
python scanner_gui.py    # For GUI
python network_scanner.py --help    # For CLI
```

### Option 3: Build Your Own Executable
1. Install build dependencies:
```bash
pip install pyinstaller pillow
```
2. Run the build script:
```bash
build.bat    # Windows
./build.sh   # Linux/Mac
```
3. Find your executable in `dist/NetworkScanner.exe`

## Usage

### Command Line Interface

Basic scan of a single host:
```bash
python network_scanner.py 192.168.1.1
```

Scan a network range:
```bash
python network_scanner.py 192.168.1.0/24
```

Scan specific ports:
```bash
python network_scanner.py 192.168.1.1 -p 22,80,443,8080
```

Scan port range:
```bash
python network_scanner.py 192.168.1.1 -p 1-1000
```

Use preset port lists:
```bash
python network_scanner.py 192.168.1.1 --top-20
python network_scanner.py 192.168.1.1 --top-100
python network_scanner.py 192.168.1.1 --top-1000
```

Export results:
```bash
python network_scanner.py 192.168.1.0/24 -oJ results.json
python network_scanner.py 192.168.1.0/24 -oC results.csv
```

UDP scan:
```bash
python network_scanner.py 192.168.1.1 -sU -p 53,67,68,123,161
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `-p, --ports` | Port specification (e.g., 22,80,443 or 1-1000) |
| `-t, --timeout` | Connection timeout in seconds (default: 1.0) |
| `-T, --threads` | Maximum threads (default: 100) |
| `--top-20` | Scan top 20 common ports |
| `--top-100` | Scan top 100 common ports |
| `--top-1000` | Scan top 1000 common ports |
| `--all-ports` | Scan all 65535 ports |
| `-sT` | TCP connect scan (default) |
| `-sU` | UDP scan |
| `--discovery` | Discovery method: icmp, tcp, all (default: icmp) |
| `-oJ` | Output to JSON file |
| `-oC` | Output to CSV file |
| `-q, --quiet` | Quiet mode (less output) |
| `-h, --help` | Show help message |

### Graphical Interface

Launch the GUI:
```bash
python scanner_gui.py
```

The GUI provides:
- Easy target and port configuration
- Real-time scan progress
- Results displayed in organized tables
- One-click export to JSON/CSV
- Log viewer for scan activity

## Examples

### Discover hosts on a network
```bash
python network_scanner.py 192.168.1.0/24 --top-20
```

### Comprehensive scan of a server
```bash
python network_scanner.py webserver.example.com --top-1000 -oJ scan_results.json
```

### Quick check of common services
```bash
python network_scanner.py 10.0.0.1 -p 22,80,443,3389,5900
```

### UDP service discovery
```bash
python network_scanner.py 192.168.1.1 -sU -p 53,67,123,161,500
```

## Output Format

### JSON Export
```json
{
  "scan_time": "2024-01-15T10:30:00",
  "hosts": [
    {
      "ip": "192.168.1.1",
      "hostname": "router.local",
      "mac_address": "AA:BB:CC:DD:EE:FF",
      "is_up": true,
      "os_guess": "Linux/Unix (TTL ~64)",
      "ports": [
        {
          "port": 22,
          "state": "open",
          "service": "SSH",
          "banner": "SSH-2.0-OpenSSH_8.2p1",
          "protocol": "tcp"
        }
      ]
    }
  ]
}
```

### CSV Export
```csv
IP,Hostname,MAC,OS Guess,Port,Protocol,State,Service,Banner
192.168.1.1,router.local,AA:BB:CC:DD:EE:FF,Linux/Unix,22,tcp,open,SSH,SSH-2.0-OpenSSH_8.2p1
```

## Architecture

```
network_scanner.py    - Core scanner module (CLI)
├── HostDiscovery    - Host discovery methods
├── PortScanner      - TCP/UDP port scanning
├── BannerGrabber    - Service banner retrieval
├── ServiceIdentifier - Service identification
├── OSFingerprinter  - OS detection
└── NetworkScanner   - Main scanner orchestration

scanner_gui.py        - Graphical user interface
└── ScannerGUI       - Tkinter-based GUI
```

## Legal Disclaimer

This tool is intended for:
- Network administrators managing their own networks
- Security professionals with proper authorization
- Educational purposes

**Important**: Only scan networks and systems you own or have explicit permission to test. Unauthorized scanning may be illegal in your jurisdiction.

## Limitations

- SYN scanning requires raw socket access (not available without special privileges on Windows)
- ICMP ping may be blocked by firewalls
- UDP scanning can be slow and unreliable
- Some antivirus software may flag network scanning activity

## Troubleshooting

### "Not running as administrator" warning
Some features require administrator privileges. Right-click on Command Prompt or PowerShell and select "Run as administrator".

### Slow scans
- Reduce the number of ports or threads
- Increase timeout for slower networks
- Use TCP discovery instead of ICMP if ping is blocked

### No hosts found
- Check if target hosts are online
- Try different discovery methods (--discovery tcp)
- Verify network connectivity

## License

MIT License - Feel free to use, modify, and distribute.

## Author

**Kavishka Kalhara**  
Computer Engineering Undergraduate  
Faculty of Engineering, University of Ruhuna

[![GitHub](https://img.shields.io/badge/GitHub-kavishkakalhara1-181717?style=flat&logo=github)](https://github.com/kavishkakalhara1)

## Contributing

Contributions welcome! Please feel free to submit issues and pull requests on [GitHub](https://github.com/kavishkakalhara1).
