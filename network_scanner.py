"""
Advanced Network Scanner for Windows
Features:
- Host discovery (ARP, ICMP, TCP)
- Port scanning (TCP Connect, SYN, UDP)
- Service detection
- OS fingerprinting
- Network interface enumeration
- Multithreaded scanning
- Export results to JSON/CSV
"""

import socket
import struct
import threading
import concurrent.futures
import ipaddress
import json
import csv
import time
import sys
import os
import subprocess
import ctypes
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from collections import defaultdict

# Check for admin privileges on Windows
def is_admin():
    """Check if running with administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


@dataclass
class PortResult:
    """Represents a scanned port result."""
    port: int
    state: str  # open, closed, filtered
    service: str = ""
    banner: str = ""
    protocol: str = "tcp"


@dataclass
class HostResult:
    """Represents a scanned host result."""
    ip: str
    hostname: str = ""
    mac_address: str = ""
    is_up: bool = False
    os_guess: str = ""
    ports: List[PortResult] = field(default_factory=list)
    scan_time: float = 0.0
    discovery_method: str = ""


class ServiceIdentifier:
    """Identifies services based on port numbers and banners."""
    
    COMMON_PORTS = {
        20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
        53: "DNS", 67: "DHCP", 68: "DHCP", 69: "TFTP", 80: "HTTP",
        110: "POP3", 119: "NNTP", 123: "NTP", 135: "RPC", 137: "NetBIOS",
        138: "NetBIOS", 139: "NetBIOS", 143: "IMAP", 161: "SNMP",
        162: "SNMP-Trap", 389: "LDAP", 443: "HTTPS", 445: "SMB",
        465: "SMTPS", 514: "Syslog", 587: "SMTP", 636: "LDAPS",
        993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1434: "MSSQL",
        1521: "Oracle", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL",
        5900: "VNC", 5985: "WinRM", 5986: "WinRM-SSL", 6379: "Redis",
        8080: "HTTP-Proxy", 8443: "HTTPS-Alt", 27017: "MongoDB"
    }
    
    @classmethod
    def identify(cls, port: int, banner: str = "") -> str:
        """Identify service based on port and banner."""
        if banner:
            banner_lower = banner.lower()
            if "ssh" in banner_lower:
                return "SSH"
            elif "http" in banner_lower:
                return "HTTP"
            elif "ftp" in banner_lower:
                return "FTP"
            elif "smtp" in banner_lower:
                return "SMTP"
            elif "mysql" in banner_lower:
                return "MySQL"
            elif "microsoft" in banner_lower and "sql" in banner_lower:
                return "MSSQL"
        
        return cls.COMMON_PORTS.get(port, "Unknown")


class BannerGrabber:
    """Grabs service banners from open ports."""
    
    PROBES = {
        "http": b"GET / HTTP/1.0\r\n\r\n",
        "https": b"GET / HTTP/1.0\r\n\r\n",
        "ftp": b"",
        "ssh": b"",
        "smtp": b"EHLO scanner\r\n",
        "pop3": b"",
        "imap": b"",
    }
    
    @staticmethod
    def grab(ip: str, port: int, timeout: float = 2.0) -> str:
        """Attempt to grab banner from service."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((ip, port))
            
            # Send probe based on common service ports
            if port in [80, 8080, 8000, 8888]:
                sock.send(b"GET / HTTP/1.0\r\nHost: " + ip.encode() + b"\r\n\r\n")
            elif port == 25 or port == 587:
                sock.send(b"EHLO scanner\r\n")
            else:
                # Just wait for banner
                pass
            
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            sock.close()
            return banner[:200]  # Limit banner length
        except:
            return ""


class HostDiscovery:
    """Discovers live hosts on the network."""
    
    @staticmethod
    def ping_host(ip: str, timeout: float = 1.0) -> Tuple[bool, str]:
        """Ping a host using ICMP (via system ping command)."""
        try:
            # Use Windows ping command
            result = subprocess.run(
                ["ping", "-n", "1", "-w", str(int(timeout * 1000)), str(ip)],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            is_up = result.returncode == 0
            return is_up, "ICMP"
        except:
            return False, ""
    
    @staticmethod
    def tcp_ping(ip: str, port: int = 80, timeout: float = 1.0) -> Tuple[bool, str]:
        """Check if host is up using TCP connection."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((str(ip), port))
            sock.close()
            return result == 0, f"TCP:{port}"
        except:
            return False, ""
    
    @staticmethod
    def arp_scan(network: str) -> Dict[str, str]:
        """Get ARP table entries (works on local network)."""
        arp_table = {}
        try:
            result = subprocess.run(
                ["arp", "-a"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            for line in result.stdout.split('\n'):
                parts = line.split()
                if len(parts) >= 2:
                    ip = parts[0]
                    try:
                        ipaddress.ip_address(ip)
                        if len(parts) >= 2 and '-' in parts[1]:
                            arp_table[ip] = parts[1].replace('-', ':').upper()
                    except ValueError:
                        continue
        except:
            pass
        return arp_table


class PortScanner:
    """Scans ports on target hosts."""
    
    def __init__(self, timeout: float = 1.0, max_threads: int = 100):
        self.timeout = timeout
        self.max_threads = max_threads
        self.banner_grabber = BannerGrabber()
    
    def tcp_connect_scan(self, ip: str, port: int) -> PortResult:
        """Perform TCP connect scan on a single port."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((str(ip), port))
            sock.close()
            
            if result == 0:
                banner = self.banner_grabber.grab(str(ip), port, self.timeout)
                service = ServiceIdentifier.identify(port, banner)
                return PortResult(port=port, state="open", service=service, banner=banner)
            else:
                return PortResult(port=port, state="closed")
        except socket.timeout:
            return PortResult(port=port, state="filtered")
        except:
            return PortResult(port=port, state="closed")
    
    def udp_scan(self, ip: str, port: int) -> PortResult:
        """Perform UDP scan on a single port."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.timeout)
            sock.sendto(b"\x00", (str(ip), port))
            
            try:
                data, addr = sock.recvfrom(1024)
                sock.close()
                return PortResult(port=port, state="open", protocol="udp",
                                service=ServiceIdentifier.identify(port))
            except socket.timeout:
                sock.close()
                return PortResult(port=port, state="open|filtered", protocol="udp",
                                service=ServiceIdentifier.identify(port))
        except:
            return PortResult(port=port, state="closed", protocol="udp")
    
    def scan_ports(self, ip: str, ports: List[int], scan_type: str = "tcp") -> List[PortResult]:
        """Scan multiple ports on a host using thread pool."""
        results = []
        scan_func = self.tcp_connect_scan if scan_type == "tcp" else self.udp_scan
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {executor.submit(scan_func, ip, port): port for port in ports}
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    pass
        
        return sorted(results, key=lambda x: x.port)


class OSFingerprinter:
    """Attempts to identify the operating system of a target."""
    
    @staticmethod
    def fingerprint_by_ttl(ip: str) -> str:
        """Guess OS based on TTL value from ping."""
        try:
            result = subprocess.run(
                ["ping", "-n", "1", str(ip)],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            for line in result.stdout.split('\n'):
                if "TTL=" in line or "ttl=" in line:
                    ttl_start = line.lower().find("ttl=") + 4
                    ttl_str = ""
                    for char in line[ttl_start:]:
                        if char.isdigit():
                            ttl_str += char
                        else:
                            break
                    
                    if ttl_str:
                        ttl = int(ttl_str)
                        if ttl <= 64:
                            return "Linux/Unix (TTL ~64)"
                        elif ttl <= 128:
                            return "Windows (TTL ~128)"
                        elif ttl <= 255:
                            return "Cisco/Network Device (TTL ~255)"
        except:
            pass
        return "Unknown"
    
    @staticmethod
    def fingerprint_by_ports(open_ports: List[int]) -> str:
        """Guess OS based on open ports."""
        windows_indicators = [135, 139, 445, 3389, 5985, 5986]
        linux_indicators = [22]
        
        has_windows = any(p in open_ports for p in windows_indicators)
        has_linux = any(p in open_ports for p in linux_indicators)
        
        if has_windows and not has_linux:
            return "Likely Windows"
        elif has_linux and not has_windows:
            return "Likely Linux/Unix"
        elif has_windows and has_linux:
            return "Could be Windows with SSH or Linux with Samba"
        return ""


class NetworkScanner:
    """Main network scanner class with all features."""
    
    # Common port lists
    TOP_20_PORTS = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 
                   445, 993, 995, 1433, 3306, 3389, 5432, 5900, 8080, 8443]
    
    TOP_100_PORTS = [1, 3, 4, 6, 7, 9, 13, 17, 19, 20, 21, 22, 23, 24, 25, 26, 30, 32, 33, 37,
                    42, 43, 49, 53, 70, 79, 80, 81, 82, 83, 84, 85, 88, 89, 90, 99, 100, 106,
                    109, 110, 111, 113, 119, 125, 135, 139, 143, 144, 146, 161, 163, 179, 199,
                    211, 212, 222, 254, 255, 256, 259, 264, 280, 301, 306, 311, 340, 366, 389,
                    406, 407, 416, 417, 425, 427, 443, 444, 445, 458, 464, 465, 481, 497, 500,
                    512, 513, 514, 515, 524, 541, 543, 544, 545, 548, 554, 555, 563, 587, 593]
    
    TOP_1000_PORTS = list(range(1, 1001)) + [1433, 1521, 3306, 3389, 5432, 5900, 6379, 8080, 8443, 27017]
    
    def __init__(self, timeout: float = 1.0, max_threads: int = 100, verbose: bool = True):
        self.timeout = timeout
        self.max_threads = max_threads
        self.verbose = verbose
        self.port_scanner = PortScanner(timeout, max_threads)
        self.discovery = HostDiscovery()
        self.fingerprinter = OSFingerprinter()
        self.results: List[HostResult] = []
        self._lock = threading.Lock()
    
    def log(self, message: str):
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(f"[*] {message}")
    
    def discover_hosts(self, network: str, method: str = "icmp") -> List[str]:
        """Discover live hosts on a network."""
        self.log(f"Starting host discovery on {network} using {method}...")
        
        try:
            net = ipaddress.ip_network(network, strict=False)
        except ValueError as e:
            print(f"[-] Invalid network: {e}")
            return []
        
        live_hosts = []
        arp_table = self.discovery.arp_scan(network)
        
        def check_host(ip):
            ip_str = str(ip)
            is_up = False
            discovery_method = ""
            
            if method == "icmp" or method == "all":
                is_up, discovery_method = self.discovery.ping_host(ip_str, self.timeout)
            
            if not is_up and (method == "tcp" or method == "all"):
                for port in [80, 443, 22, 445]:
                    is_up, discovery_method = self.discovery.tcp_ping(ip_str, port, self.timeout)
                    if is_up:
                        break
            
            if is_up:
                mac = arp_table.get(ip_str, "")
                with self._lock:
                    live_hosts.append(ip_str)
                    self.log(f"Host {ip_str} is UP ({discovery_method})" + 
                            (f" MAC: {mac}" if mac else ""))
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            list(executor.map(check_host, net.hosts()))
        
        self.log(f"Found {len(live_hosts)} live hosts")
        return live_hosts
    
    def scan_host(self, ip: str, ports: List[int] = None, 
                  scan_type: str = "tcp", discover: bool = True) -> HostResult:
        """Scan a single host."""
        if ports is None:
            ports = self.TOP_20_PORTS
        
        start_time = time.time()
        result = HostResult(ip=ip)
        
        # Check if host is up
        if discover:
            is_up, method = self.discovery.ping_host(ip, self.timeout)
            if not is_up:
                is_up, method = self.discovery.tcp_ping(ip, 80, self.timeout)
            result.is_up = is_up
            result.discovery_method = method
        else:
            result.is_up = True
        
        if not result.is_up:
            self.log(f"Host {ip} appears to be down")
            return result
        
        # Get hostname
        try:
            result.hostname = socket.gethostbyaddr(ip)[0]
        except:
            result.hostname = ""
        
        # Get MAC address from ARP table
        arp_table = self.discovery.arp_scan("")
        result.mac_address = arp_table.get(ip, "")
        
        # Scan ports
        self.log(f"Scanning {len(ports)} ports on {ip}...")
        port_results = self.port_scanner.scan_ports(ip, ports, scan_type)
        result.ports = [p for p in port_results if p.state == "open"]
        
        # OS fingerprinting
        open_port_nums = [p.port for p in result.ports]
        ttl_guess = self.fingerprinter.fingerprint_by_ttl(ip)
        port_guess = self.fingerprinter.fingerprint_by_ports(open_port_nums)
        result.os_guess = ttl_guess if ttl_guess != "Unknown" else port_guess
        
        result.scan_time = time.time() - start_time
        
        return result
    
    def scan_network(self, network: str, ports: List[int] = None,
                     scan_type: str = "tcp", discovery_method: str = "icmp") -> List[HostResult]:
        """Scan an entire network."""
        if ports is None:
            ports = self.TOP_20_PORTS
        
        self.log(f"Starting network scan on {network}")
        start_time = time.time()
        
        # Discover live hosts
        live_hosts = self.discover_hosts(network, discovery_method)
        
        if not live_hosts:
            self.log("No live hosts found")
            return []
        
        # Scan each host
        results = []
        for ip in live_hosts:
            result = self.scan_host(ip, ports, scan_type, discover=False)
            result.is_up = True
            results.append(result)
            
            # Print results
            if result.ports:
                print(f"\n[+] {ip}" + (f" ({result.hostname})" if result.hostname else ""))
                if result.os_guess:
                    print(f"    OS: {result.os_guess}")
                print(f"    Open ports:")
                for port in result.ports:
                    print(f"      {port.port}/{port.protocol} - {port.service}" +
                          (f" - {port.banner[:50]}" if port.banner else ""))
        
        self.results = results
        total_time = time.time() - start_time
        self.log(f"\nScan completed in {total_time:.2f} seconds")
        
        return results
    
    def scan_single_target(self, target: str, ports: List[int] = None,
                           scan_type: str = "tcp") -> HostResult:
        """Scan a single target IP or hostname."""
        if ports is None:
            ports = self.TOP_100_PORTS
        
        # Resolve hostname if needed
        try:
            ip = socket.gethostbyname(target)
        except socket.gaierror:
            print(f"[-] Could not resolve hostname: {target}")
            return HostResult(ip=target)
        
        self.log(f"Scanning {target}" + (f" ({ip})" if ip != target else ""))
        
        result = self.scan_host(ip, ports, scan_type)
        if target != ip:
            result.hostname = target
        
        # Print results
        if result.is_up:
            print(f"\n[+] {result.ip}" + (f" ({result.hostname})" if result.hostname else ""))
            if result.os_guess:
                print(f"    OS: {result.os_guess}")
            if result.mac_address:
                print(f"    MAC: {result.mac_address}")
            print(f"    Open ports: {len(result.ports)}")
            for port in result.ports:
                print(f"      {port.port}/{port.protocol} - {port.service}" +
                      (f" - {port.banner[:50]}" if port.banner else ""))
        else:
            print(f"[-] Host {target} appears to be down")
        
        self.results = [result]
        return result
    
    def export_json(self, filename: str):
        """Export results to JSON file."""
        data = {
            "scan_time": datetime.now().isoformat(),
            "hosts": []
        }
        
        for host in self.results:
            host_dict = {
                "ip": host.ip,
                "hostname": host.hostname,
                "mac_address": host.mac_address,
                "is_up": host.is_up,
                "os_guess": host.os_guess,
                "scan_time": host.scan_time,
                "ports": [asdict(p) for p in host.ports]
            }
            data["hosts"].append(host_dict)
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.log(f"Results exported to {filename}")
    
    def export_csv(self, filename: str):
        """Export results to CSV file."""
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["IP", "Hostname", "MAC", "OS Guess", "Port", 
                           "Protocol", "State", "Service", "Banner"])
            
            for host in self.results:
                if host.ports:
                    for port in host.ports:
                        writer.writerow([
                            host.ip, host.hostname, host.mac_address, host.os_guess,
                            port.port, port.protocol, port.state, port.service, port.banner
                        ])
                else:
                    writer.writerow([
                        host.ip, host.hostname, host.mac_address, host.os_guess,
                        "", "", "", "", ""
                    ])
        
        self.log(f"Results exported to {filename}")
    
    def print_summary(self):
        """Print a summary of scan results."""
        total_hosts = len(self.results)
        up_hosts = sum(1 for h in self.results if h.is_up)
        total_open_ports = sum(len(h.ports) for h in self.results)
        
        print("\n" + "=" * 50)
        print("SCAN SUMMARY")
        print("=" * 50)
        print(f"Total hosts scanned: {total_hosts}")
        print(f"Hosts up: {up_hosts}")
        print(f"Total open ports: {total_open_ports}")
        
        # Service summary
        services = defaultdict(int)
        for host in self.results:
            for port in host.ports:
                services[port.service] += 1
        
        if services:
            print("\nServices found:")
            for service, count in sorted(services.items(), key=lambda x: -x[1]):
                print(f"  {service}: {count}")
        print("=" * 50)


def parse_ports(port_str: str) -> List[int]:
    """Parse port specification string."""
    ports = set()
    
    for part in port_str.split(','):
        part = part.strip()
        if '-' in part:
            start, end = part.split('-')
            ports.update(range(int(start), int(end) + 1))
        else:
            ports.add(int(part))
    
    return sorted(list(ports))


def print_banner():
    """Print application banner."""
    banner = """
    ╔═══════════════════════════════════════════════════╗
    ║        Advanced Network Scanner v1.0              ║
    ║              for Windows                          ║
    ╚═══════════════════════════════════════════════════╝
    """
    print(banner)


def print_help():
    """Print help message."""
    help_text = """
Usage: python network_scanner.py [options] <target>

Target:
  Single IP:     192.168.1.1
  Network:       192.168.1.0/24
  Hostname:      example.com

Options:
  -p, --ports    Port specification (e.g., 22,80,443 or 1-1000)
  -t, --timeout  Connection timeout in seconds (default: 1.0)
  -T, --threads  Maximum threads (default: 100)
  --top-20       Scan top 20 common ports
  --top-100      Scan top 100 common ports
  --top-1000     Scan top 1000 common ports
  --all-ports    Scan all ports (1-65535)
  -sU            UDP scan
  -sT            TCP connect scan (default)
  --discovery    Discovery method: icmp, tcp, all (default: icmp)
  -oJ            Output to JSON file
  -oC            Output to CSV file
  -q, --quiet    Quiet mode (less output)
  -h, --help     Show this help message

Examples:
  python network_scanner.py 192.168.1.1
  python network_scanner.py 192.168.1.0/24 --top-100
  python network_scanner.py 192.168.1.1 -p 22,80,443,8080
  python network_scanner.py 192.168.1.1 -p 1-1000 -oJ results.json
  python network_scanner.py scanme.nmap.org --top-20
    """
    print(help_text)


def main():
    """Main entry point."""
    print_banner()
    
    if len(sys.argv) < 2:
        print_help()
        return
    
    # Parse arguments
    args = sys.argv[1:]
    target = None
    ports = None
    timeout = 1.0
    threads = 100
    scan_type = "tcp"
    discovery = "icmp"
    json_file = None
    csv_file = None
    verbose = True
    
    i = 0
    while i < len(args):
        arg = args[i]
        
        if arg in ['-h', '--help']:
            print_help()
            return
        elif arg in ['-p', '--ports']:
            i += 1
            ports = parse_ports(args[i])
        elif arg in ['-t', '--timeout']:
            i += 1
            timeout = float(args[i])
        elif arg in ['-T', '--threads']:
            i += 1
            threads = int(args[i])
        elif arg == '--top-20':
            ports = NetworkScanner.TOP_20_PORTS
        elif arg == '--top-100':
            ports = NetworkScanner.TOP_100_PORTS
        elif arg == '--top-1000':
            ports = NetworkScanner.TOP_1000_PORTS
        elif arg == '--all-ports':
            ports = list(range(1, 65536))
        elif arg == '-sU':
            scan_type = "udp"
        elif arg == '-sT':
            scan_type = "tcp"
        elif arg == '--discovery':
            i += 1
            discovery = args[i]
        elif arg == '-oJ':
            i += 1
            json_file = args[i]
        elif arg == '-oC':
            i += 1
            csv_file = args[i]
        elif arg in ['-q', '--quiet']:
            verbose = False
        elif not arg.startswith('-'):
            target = arg
        
        i += 1
    
    if not target:
        print("[-] No target specified")
        print_help()
        return
    
    # Check admin privileges for certain operations
    if not is_admin():
        print("[!] Warning: Not running as administrator. Some features may be limited.")
    
    # Create scanner
    scanner = NetworkScanner(timeout=timeout, max_threads=threads, verbose=verbose)
    
    # Determine if target is a network or single host
    try:
        if '/' in target:
            # Network scan
            scanner.scan_network(target, ports, scan_type, discovery)
        else:
            # Single target scan
            scanner.scan_single_target(target, ports, scan_type)
    except KeyboardInterrupt:
        print("\n[!] Scan interrupted by user")
    
    # Export results
    if json_file:
        scanner.export_json(json_file)
    if csv_file:
        scanner.export_csv(csv_file)
    
    # Print summary
    scanner.print_summary()


if __name__ == "__main__":
    main()
