"""
Network Scanner GUI - Graphical interface with Modern Hacker Theme
Features:
- Cyberpunk-style dark theme UI
- Real-time scan progress
- Results visualization
- Export capabilities
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import queue
from datetime import datetime
import sys
import os

# Import the scanner module
from network_scanner import (
    NetworkScanner, HostResult, PortResult, 
    parse_ports, is_admin
)


class ScannerGUI:
    """Main GUI application for the network scanner."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("◢◤ NETWORK SCANNER v1.0 ◥◣")
        self.root.geometry("1000x750")
        self.root.minsize(900, 650)
        
        # Hacker theme colors
        self.bg_color = "#0a0e27"
        self.bg_secondary = "#1a1f3a"
        self.accent_green = "#00ff41"
        self.accent_cyan = "#00d9ff"
        self.accent_red = "#ff0055"
        self.text_color = "#00ff41"
        self.text_secondary = "#888888"
        
        # Configure root window
        self.root.configure(bg=self.bg_color)
        
        # Scanner instance
        self.scanner = None
        self.scan_thread = None
        self.is_scanning = False
        self.message_queue = queue.Queue()
        
        # Configure styles
        self.setup_styles()
        
        # Create GUI elements
        self.create_menu()
        self.create_main_frame()
        
        # Start message processing
        self.process_messages()
        
        # Check admin status
        if not is_admin():
            self.log_message("⚠ WARNING: Not running as administrator. Some features may be limited.", "warning")
    
    def setup_styles(self):
        """Configure ttk styles with hacker theme."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure(".", 
                       background=self.bg_color,
                       foreground=self.accent_green,
                       fieldbackground=self.bg_secondary,
                       bordercolor=self.accent_cyan,
                       darkcolor=self.bg_color,
                       lightcolor=self.bg_secondary,
                       troughcolor=self.bg_secondary,
                       selectbackground=self.accent_cyan,
                       selectforeground=self.bg_color,
                       font=("Consolas", 9))
        
        # Labels
        style.configure("Title.TLabel", 
                       font=("Courier New", 16, "bold"),
                       foreground=self.accent_cyan,
                       background=self.bg_color)
        style.configure("Header.TLabel", 
                       font=("Consolas", 10, "bold"),
                       foreground=self.accent_green,
                       background=self.bg_secondary)
        style.configure("TLabel",
                       font=("Consolas", 9),
                       foreground=self.accent_green,
                       background=self.bg_secondary)
        
        # Frames
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabelframe", 
                       background=self.bg_secondary,
                       foreground=self.accent_cyan,
                       bordercolor=self.accent_cyan,
                       relief="solid",
                       borderwidth=2)
        style.configure("TLabelframe.Label",
                       font=("Courier New", 10, "bold"),
                       foreground=self.accent_cyan,
                       background=self.bg_secondary)
        
        # Buttons
        style.configure("Scan.TButton",
                       font=("Courier New", 11, "bold"),
                       foreground=self.bg_color,
                       background=self.accent_green,
                       borderwidth=2,
                       relief="flat",
                       padding=8)
        style.map("Scan.TButton",
                 foreground=[("pressed", self.bg_color), ("active", self.bg_color)],
                 background=[("pressed", self.accent_cyan), ("active", self.accent_cyan)])
        
        style.configure("TButton",
                       font=("Consolas", 9),
                       foreground=self.bg_color,
                       background=self.accent_green,
                       borderwidth=1,
                       relief="flat")
        style.map("TButton",
                 foreground=[("pressed", self.bg_color), ("active", self.bg_color)],
                 background=[("pressed", self.accent_cyan), ("active", self.accent_cyan)])
        
        # Entry widgets
        style.configure("TEntry",
                       fieldbackground=self.bg_secondary,
                       foreground=self.accent_green,
                       bordercolor=self.accent_cyan,
                       lightcolor=self.accent_cyan,
                       darkcolor=self.accent_cyan,
                       borderwidth=2,
                       relief="solid")
        
        # Combobox
        style.configure("TCombobox",
                       fieldbackground=self.bg_secondary,
                       foreground=self.accent_green,
                       background=self.bg_secondary,
                       bordercolor=self.accent_cyan,
                       arrowcolor=self.accent_cyan,
                       borderwidth=2)
        style.map("TCombobox",
                 fieldbackground=[("readonly", self.bg_secondary)],
                 selectbackground=[("readonly", self.bg_secondary)])
        
        # Radiobutton
        style.configure("TRadiobutton",
                       background=self.bg_secondary,
                       foreground=self.accent_green,
                       indicatorcolor=self.accent_cyan,
                       font=("Consolas", 9))
        style.map("TRadiobutton",
                 background=[("active", self.bg_secondary)],
                 foreground=[("active", self.accent_cyan)])
        
        # Notebook (tabs)
        style.configure("TNotebook",
                       background=self.bg_color,
                       bordercolor=self.accent_cyan,
                       tabmargins=[2, 5, 2, 0])
        style.configure("TNotebook.Tab",
                       background=self.bg_secondary,
                       foreground=self.accent_green,
                       bordercolor=self.accent_cyan,
                       padding=[20, 8],
                       font=("Courier New", 10, "bold"))
        style.map("TNotebook.Tab",
                 background=[("selected", self.bg_color)],
                 foreground=[("selected", self.accent_cyan)],
                 expand=[("selected", [1, 1, 1, 0])])
        
        # Treeview
        style.configure("Treeview",
                       background=self.bg_secondary,
                       foreground=self.accent_green,
                       fieldbackground=self.bg_secondary,
                       bordercolor=self.accent_cyan,
                       borderwidth=2,
                       font=("Consolas", 9))
        style.configure("Treeview.Heading",
                       background=self.bg_color,
                       foreground=self.accent_cyan,
                       borderwidth=1,
                       relief="solid",
                       font=("Courier New", 10, "bold"))
        style.map("Treeview",
                 background=[("selected", self.accent_cyan)],
                 foreground=[("selected", self.bg_color)])
        style.map("Treeview.Heading",
                 background=[("active", self.bg_secondary)],
                 foreground=[("active", self.accent_green)])
        
        # Progressbar
        style.configure("TProgressbar",
                       background=self.accent_green,
                       troughcolor=self.bg_secondary,
                       bordercolor=self.accent_cyan,
                       lightcolor=self.accent_green,
                       darkcolor=self.accent_green,
                       borderwidth=2)
        
        # Scrollbar
        style.configure("Vertical.TScrollbar",
                       background=self.bg_secondary,
                       troughcolor=self.bg_color,
                       bordercolor=self.accent_cyan,
                       arrowcolor=self.accent_green,
                       borderwidth=1)
        style.configure("Horizontal.TScrollbar",
                       background=self.bg_secondary,
                       troughcolor=self.bg_color,
                       bordercolor=self.accent_cyan,
                       arrowcolor=self.accent_green,
                       borderwidth=1)
    
    def create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root, bg=self.bg_secondary, fg=self.accent_green,
                         activebackground=self.accent_cyan, activeforeground=self.bg_color)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.bg_secondary, fg=self.accent_green,
                           activebackground=self.accent_cyan, activeforeground=self.bg_color)
        menubar.add_cascade(label="⚡ File", menu=file_menu)
        file_menu.add_command(label="Export to JSON", command=self.export_json)
        file_menu.add_command(label="Export to CSV", command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.bg_secondary, fg=self.accent_green,
                           activebackground=self.accent_cyan, activeforeground=self.bg_color)
        menubar.add_cascade(label="⚡ Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_main_frame(self):
        """Create the main application frame."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title with ASCII art style
        title_frame = tk.Frame(main_frame, bg=self.bg_color, highlightthickness=2, 
                              highlightbackground=self.accent_cyan)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = ttk.Label(title_frame, 
                               text="⟨⟨⟨ NETWORK SCANNER ⟩⟩⟩\n[ ADVANCED RECONNAISSANCE SYSTEM ]", 
                               style="Title.TLabel",
                               justify=tk.CENTER)
        title_label.pack(pady=10)
        
        # Configuration frame
        config_frame = ttk.LabelFrame(main_frame, text="⚡ SCAN CONFIGURATION", padding="15")
        config_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Target row
        target_frame = ttk.Frame(config_frame)
        target_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(target_frame, text="► TARGET:", width=12).pack(side=tk.LEFT)
        self.target_entry = ttk.Entry(target_frame, width=40, font=("Consolas", 10))
        self.target_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.target_entry.insert(0, "192.168.1.0/24")
        
        info_label = ttk.Label(target_frame, text="⟨ IP, hostname, or CIDR ⟩")
        info_label.pack(side=tk.LEFT)
        
        # Ports row
        ports_frame = ttk.Frame(config_frame)
        ports_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(ports_frame, text="► PORTS:", width=12).pack(side=tk.LEFT)
        
        self.port_preset = tk.StringVar(value="top20")
        port_options = [
            ("◉ Top 20", "top20"),
            ("◉ Top 100", "top100"),
            ("◉ Top 1000", "top1000"),
            ("◉ Custom", "custom")
        ]
        
        for text, value in port_options:
            ttk.Radiobutton(ports_frame, text=text, variable=self.port_preset, 
                          value=value, command=self.toggle_custom_ports).pack(side=tk.LEFT, padx=5)
        
        # Custom ports entry
        custom_ports_frame = ttk.Frame(config_frame)
        custom_ports_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(custom_ports_frame, text="  CUSTOM:", width=12).pack(side=tk.LEFT)
        self.custom_ports_entry = ttk.Entry(custom_ports_frame, width=40, state="disabled", font=("Consolas", 10))
        self.custom_ports_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.custom_ports_entry.insert(0, "22,80,443,8080")
        ttk.Label(custom_ports_frame, text="⟨ e.g., 22,80,443 or 1-1000 ⟩").pack(side=tk.LEFT)
        
        # Options row
        options_frame = ttk.Frame(config_frame)
        options_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(options_frame, text="► SCAN TYPE:", width=12).pack(side=tk.LEFT)
        self.scan_type = tk.StringVar(value="tcp")
        ttk.Radiobutton(options_frame, text="⚡ TCP", variable=self.scan_type, value="tcp").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(options_frame, text="⚡ UDP", variable=self.scan_type, value="udp").pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(options_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Label(options_frame, text="DISCOVERY:").pack(side=tk.LEFT, padx=(0, 5))
        self.discovery_method = tk.StringVar(value="icmp")
        discovery_combo = ttk.Combobox(options_frame, textvariable=self.discovery_method, 
                    values=["icmp", "tcp", "all"], width=8, state="readonly", font=("Consolas", 9))
        discovery_combo.pack(side=tk.LEFT)
        
        # Advanced options
        advanced_frame = ttk.Frame(config_frame)
        advanced_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(advanced_frame, text="► TIMEOUT:", width=12).pack(side=tk.LEFT)
        self.timeout_var = tk.StringVar(value="1.0")
        timeout_entry = ttk.Entry(advanced_frame, textvariable=self.timeout_var, width=8, font=("Consolas", 9))
        timeout_entry.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(advanced_frame, text="THREADS:").pack(side=tk.LEFT)
        self.threads_var = tk.StringVar(value="100")
        threads_entry = ttk.Entry(advanced_frame, textvariable=self.threads_var, width=8, font=("Consolas", 9))
        threads_entry.pack(side=tk.LEFT, padx=(5, 0))
        
        # Scan button
        button_frame = ttk.Frame(config_frame)
        button_frame.pack(fill=tk.X, pady=(15, 0))
        
        self.scan_button = ttk.Button(button_frame, text="▶ INITIALIZE SCAN", 
                                      command=self.start_scan, style="Scan.TButton")
        self.scan_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="■ TERMINATE", 
                                     command=self.stop_scan, state="disabled")
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(button_frame, text="◌ CLEAR DATA", 
                                       command=self.clear_results)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(button_frame, mode="indeterminate", length=250)
        self.progress.pack(side=tk.RIGHT, padx=5)
        
        # Results notebook
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(15, 0))
        
        # Results tree view
        results_frame = ttk.Frame(notebook)
        notebook.add(results_frame, text="⚡ SCAN RESULTS")
        
        # Create treeview with scrollbars
        tree_frame = ttk.Frame(results_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.results_tree = ttk.Treeview(tree_frame, columns=("IP", "Hostname", "Status", "OS", "Ports"),
                                         show="headings", selectmode="browse")
        
        self.results_tree.heading("IP", text="IP Address")
        self.results_tree.heading("Hostname", text="Hostname")
        self.results_tree.heading("Status", text="Status")
        self.results_tree.heading("OS", text="OS Guess")
        self.results_tree.heading("Ports", text="Open Ports")
        
        self.results_tree.column("IP", width=120)
        self.results_tree.column("Hostname", width=150)
        self.results_tree.column("Status", width=80)
        self.results_tree.column("OS", width=150)
        self.results_tree.column("Ports", width=300)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.results_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.results_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click to show details
        self.results_tree.bind("<Double-1>", self.show_host_details)
        
        # Port details view
        ports_frame = ttk.Frame(notebook)
        notebook.add(ports_frame, text="⚡ PORT DETAILS")
        
        self.ports_tree = ttk.Treeview(ports_frame, 
                                        columns=("Host", "Port", "Protocol", "State", "Service", "Banner"),
                                        show="headings", selectmode="browse")
        
        self.ports_tree.heading("Host", text="Host")
        self.ports_tree.heading("Port", text="Port")
        self.ports_tree.heading("Protocol", text="Protocol")
        self.ports_tree.heading("State", text="State")
        self.ports_tree.heading("Service", text="Service")
        self.ports_tree.heading("Banner", text="Banner")
        
        self.ports_tree.column("Host", width=120)
        self.ports_tree.column("Port", width=80)
        self.ports_tree.column("Protocol", width=80)
        self.ports_tree.column("State", width=80)
        self.ports_tree.column("Service", width=100)
        self.ports_tree.column("Banner", width=300)
        
        ports_vsb = ttk.Scrollbar(ports_frame, orient="vertical", command=self.ports_tree.yview)
        self.ports_tree.configure(yscrollcommand=ports_vsb.set)
        
        self.ports_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ports_vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Log view
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="⚡ SYSTEM LOG")
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state="disabled",
                                                  font=("Consolas", 9),
                                                  bg=self.bg_secondary,
                                                  fg=self.accent_green,
                                                  insertbackground=self.accent_cyan,
                                                  selectbackground=self.accent_cyan,
                                                  selectforeground=self.bg_color,
                                                  relief="solid",
                                                  borderwidth=2,
                                                  highlightthickness=0)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Configure log text tags
        self.log_text.tag_configure("info", foreground=self.accent_green)
        self.log_text.tag_configure("success", foreground=self.accent_cyan)
        self.log_text.tag_configure("warning", foreground="#ffaa00")
        self.log_text.tag_configure("error", foreground=self.accent_red)
        
        # Status bar
        self.status_var = tk.StringVar(value="⟫ SYSTEM READY")
        status_bar = tk.Label(main_frame, textvariable=self.status_var, 
                            bg=self.bg_secondary, fg=self.accent_cyan,
                            font=("Courier New", 10, "bold"),
                            relief="solid", borderwidth=2,
                            anchor="w", padx=10, pady=5)
        status_bar.pack(fill=tk.X, pady=(10, 0))
    
    def toggle_custom_ports(self):
        """Enable/disable custom ports entry based on selection."""
        if self.port_preset.get() == "custom":
            self.custom_ports_entry.config(state="normal")
        else:
            self.custom_ports_entry.config(state="disabled")
    
    def get_ports(self):
        """Get the list of ports to scan."""
        preset = self.port_preset.get()
        
        if preset == "top20":
            return NetworkScanner.TOP_20_PORTS
        elif preset == "top100":
            return NetworkScanner.TOP_100_PORTS
        elif preset == "top1000":
            return NetworkScanner.TOP_1000_PORTS
        else:
            return parse_ports(self.custom_ports_entry.get())
    
    def log_message(self, message: str, level: str = "info"):
        """Add a message to the log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = "█" if level == "info" else "▓" if level == "success" else "▒" if level == "warning" else "░"
        self.message_queue.put(("log", f"{prefix} [{timestamp}] {message}", level))
    
    def process_messages(self):
        """Process messages from the queue (called from main thread)."""
        try:
            while True:
                msg_type, *data = self.message_queue.get_nowait()
                
                if msg_type == "log":
                    message, level = data
                    self.log_text.config(state="normal")
                    self.log_text.insert(tk.END, message + "\n", level)
                    self.log_text.see(tk.END)
                    self.log_text.config(state="disabled")
                
                elif msg_type == "host":
                    host = data[0]
                    self.add_host_result(host)
                
                elif msg_type == "status":
                    self.status_var.set(data[0])
                
                elif msg_type == "complete":
                    self.scan_complete()
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.process_messages)
    
    def add_host_result(self, host: HostResult):
        """Add a host result to the tree view."""
        open_ports = ", ".join([f"{p.port}/{p.service}" for p in host.ports]) if host.ports else "None"
        status = "Up" if host.is_up else "Down"
        
        self.results_tree.insert("", "end", values=(
            host.ip,
            host.hostname or "-",
            status,
            host.os_guess or "-",
            open_ports
        ))
        
        # Add to ports view
        for port in host.ports:
            self.ports_tree.insert("", "end", values=(
                host.ip,
                port.port,
                port.protocol.upper(),
                port.state,
                port.service,
                port.banner[:50] if port.banner else "-"
            ))
    
    def start_scan(self):
        """Start the network scan."""
        target = self.target_entry.get().strip()
        
        if not target:
            messagebox.showerror("Error", "Please enter a target")
            return
        
        try:
            timeout = float(self.timeout_var.get())
            threads = int(self.threads_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid timeout or thread count")
            return
        
        ports = self.get_ports()
        scan_type = self.scan_type.get()
        discovery = self.discovery_method.get()
        
        # Create scanner
        self.scanner = NetworkScanner(timeout=timeout, max_threads=threads, verbose=False)
        
        # Update UI
        self.scan_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.is_scanning = True
        self.progress.start()
        
        # Clear previous results
        self.clear_results()
        
        self.log_message(f"▶ INITIALIZING SCAN ON {target}", "info")
        self.log_message(f"  → Ports: {len(ports)} | Type: {scan_type.upper()} | Discovery: {discovery.upper()}", "info")
        
        # Start scan thread
        self.scan_thread = threading.Thread(
            target=self.run_scan,
            args=(target, ports, scan_type, discovery)
        )
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def run_scan(self, target: str, ports: list, scan_type: str, discovery: str):
        """Run the scan in a background thread."""
        try:
            if '/' in target:
                # Network scan
                self.message_queue.put(("status", f"⟫ SCANNING NETWORK {target}..."))
                
                # Discover hosts
                self.log_message("⟫ INITIATING HOST DISCOVERY...", "info")
                live_hosts = self.scanner.discover_hosts(target, discovery)
                
                if not live_hosts:
                    self.log_message("⚠ NO LIVE HOSTS DETECTED", "warning")
                else:
                    self.log_message(f"✓ DISCOVERED {len(live_hosts)} ACTIVE HOSTS", "success")
                    
                    # Scan each host
                    for i, ip in enumerate(live_hosts):
                        if not self.is_scanning:
                            break
                        
                        self.message_queue.put(("status", f"⟫ SCANNING {ip} ({i+1}/{len(live_hosts)})..."))
                        self.log_message(f"⟫ PROBING {ip}...", "info")
                        
                        result = self.scanner.scan_host(ip, ports, scan_type, discover=False)
                        result.is_up = True
                        
                        self.message_queue.put(("host", result))
                        
                        if result.ports:
                            self.log_message(f"  ✓ {len(result.ports)} PORTS OPEN ON {ip}", "success")
            else:
                # Single host scan
                self.message_queue.put(("status", f"⟫ SCANNING {target}..."))
                self.log_message(f"⟫ TARGETING {target}...", "info")
                
                result = self.scanner.scan_single_target(target, ports, scan_type)
                self.message_queue.put(("host", result))
                
                if result.is_up:
                    self.log_message(f"✓ HOST {target} ACTIVE | {len(result.ports)} PORTS OPEN", "success")
                else:
                    self.log_message(f"⚠ HOST {target} OFFLINE OR FILTERED", "warning")
        
        except Exception as e:
            self.log_message(f"✗ ERROR: {str(e)}", "error")
        
        finally:
            self.message_queue.put(("complete",))
    
    def scan_complete(self):
        """Called when scan is complete."""
        self.progress.stop()
        self.scan_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.is_scanning = False
        
        total_hosts = len(self.results_tree.get_children())
        total_ports = len(self.ports_tree.get_children())
        
        self.status_var.set(f"⟫ SCAN COMPLETE | {total_hosts} HOSTS | {total_ports} OPEN PORTS")
        self.log_message("✓ SCAN OPERATION COMPLETE", "success")
    
    def stop_scan(self):
        """Stop the current scan."""
        self.is_scanning = False
        self.log_message("■ TERMINATING SCAN OPERATION...", "warning")
    
    def clear_results(self):
        """Clear all results."""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        for item in self.ports_tree.get_children():
            self.ports_tree.delete(item)
        
        self.status_var.set("⟫ SYSTEM READY")
    
    def show_host_details(self, event):
        """Show detailed info for selected host."""
        selection = self.results_tree.selection()
        if not selection:
            return
        
        item = self.results_tree.item(selection[0])
        values = item['values']
        
        details = f"""╔═══ HOST ANALYSIS ═══╗

► IP ADDRESS: {values[0]}
► HOSTNAME: {values[1]}
► STATUS: {values[2]}
► OS DETECTION: {values[3]}
► OPEN PORTS: {values[4]}

{'═'*50}
"""
        
        messagebox.showinfo("⚡ HOST DETAILS", details)
    
    def export_json(self):
        """Export results to JSON."""
        if not self.scanner or not self.scanner.results:
            messagebox.showwarning("Warning", "No results to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            self.scanner.export_json(filename)
            self.log_message(f"✓ DATA EXPORTED TO {filename}", "success")
            messagebox.showinfo("⚡ EXPORT SUCCESS", f"Results exported to:\n{filename}")
    
    def export_csv(self):
        """Export results to CSV."""
        if not self.scanner or not self.scanner.results:
            messagebox.showwarning("Warning", "No results to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            self.scanner.export_csv(filename)
            self.log_message(f"✓ DATA EXPORTED TO {filename}", "success")
            messagebox.showinfo("⚡ EXPORT SUCCESS", f"Results exported to:\n{filename}")
    
    def show_about(self):
        """Show about dialog."""
        about_text = """╔═══════════════════════════════════════╗
║  ADVANCED NETWORK SCANNER v1.0        ║
║  RECONNAISSANCE SYSTEM                ║
╚═══════════════════════════════════════╝

► Python-based network scanner for Windows
► Modern hacker-themed interface

⚡ FEATURES:
  • Host discovery (ICMP, TCP, ARP)
  • TCP/UDP port scanning
  • Service detection & fingerprinting
  • OS fingerprinting
  • Banner grabbing
  • Multi-threaded scanning
  • Export to JSON/CSV

⚠ LEGAL NOTICE:
Created for network administration and
authorized security testing only.

USE RESPONSIBLY - Only scan networks
you own or have explicit permission to test.
"""
        messagebox.showinfo("⚡ ABOUT SCANNER", about_text)


def main():
    """Main entry point for GUI."""
    root = tk.Tk()
    app = ScannerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
