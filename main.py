import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import requests
import json
import threading
import time
from datetime import datetime, timedelta
import csv
import os
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from typing import List, Dict, Any
import base64
import webbrowser
from sms_providers import *

class ClickSendSMS:
    def __init__(self, username: str, api_key: str):
        self.username = username
        self.api_key = api_key
        self.base_url = "https://rest.clicksend.com/v3"
        self.session = requests.Session()
        self.session.auth = (username, api_key)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send a single SMS"""
        url = f"{self.base_url}/sms/send"
        data = {
            "messages": [
                {
                    "to": to,
                    "body": message,
                    "from": from_name or "SMS Tool"
                }
            ]
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS to multiple recipients"""
        url = f"{self.base_url}/sms/send"
        messages = []
        
        for recipient in recipients:
            messages.append({
                "to": recipient.get('phone', ''),
                "body": message,
                "from": from_name or "SMS Tool",
                "custom_string": recipient.get('name', '')
            })
        
        data = {"messages": messages}
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history"""
        url = f"{self.base_url}/sms/history"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class BirdSMS:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.bird.com/v1"
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def send_sms(self, to: str, message: str, from_name: str = None) -> Dict[str, Any]:
        """Send a single SMS using Bird.com API"""
        url = f"{self.base_url}/messages"
        data = {
            "to": to,
            "text": message,
            "from": from_name or "SMS Tool"
        }
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def send_bulk_sms(self, recipients: List[Dict], message: str, from_name: str = None) -> Dict[str, Any]:
        """Send bulk SMS to multiple recipients using Bird.com API"""
        url = f"{self.base_url}/messages/bulk"
        messages = []
        
        for recipient in recipients:
            messages.append({
                "to": recipient.get('phone', ''),
                "text": message,
                "from": from_name or "SMS Tool",
                "custom_string": recipient.get('name', '')
            })
        
        data = {"messages": messages}
        
        try:
            response = self.session.post(url, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_sms_history(self, limit: int = 100) -> Dict[str, Any]:
        """Get SMS history from Bird.com API"""
        url = f"{self.base_url}/messages"
        params = {"limit": limit}
        
        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Bird.com API"""
        url = f"{self.base_url}/account"
        
        try:
            response = self.session.get(url)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class SMSToolGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Advanced SMS Bulk Tool - 8+ Providers")
        self.root.geometry("1600x1000")
        self.root.minsize(1200, 800)
        
        # Initialize theme system
        self.current_theme = "dark"
        self.themes = self.define_themes()
        self.colors = self.themes[self.current_theme]
        
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Initialize database
        self.init_database()
        
        # Configure ttk styles
        self.setup_styles()
        
        # Initialize API clients
        self.current_api = None
        self.sms_history = []
        self.contacts = []
        self.provider_credentials = {}
        self.scheduled_messages = []
        self.templates = []
        self.analytics_data = {}
        
        # Initialize credential variables
        self.credential_vars = {}
        self.credential_entries = {}
        
        # Create GUI elements
        self.create_modern_ui()
        self.load_contacts()
        self.load_credentials()
        self.load_templates()
        
        # Add watermark
        self.add_watermark()
        
        # Start background tasks
        self.start_background_tasks()
    
    def define_themes(self):
        """Define multiple theme options"""
        return {
            "dark": {
                'bg_primary': '#1a1a2e',
                'bg_secondary': '#16213e',
                'bg_tertiary': '#0f3460',
                'accent_primary': '#87ceeb',
                'accent_secondary': '#ff69b4',
                'accent_tertiary': '#ffd700',
                'text_primary': '#ffffff',
                'text_secondary': '#b0b0b0',
                'text_muted': '#808080',
                'success': '#00ff7f',
                'error': '#ff6b6b',
                'warning': '#ffa500',
                'info': '#00bfff',
                'border': '#2a2a3e'
            },
            "light": {
                'bg_primary': '#ffffff',
                'bg_secondary': '#f8f9fa',
                'bg_tertiary': '#e9ecef',
                'accent_primary': '#007bff',
                'accent_secondary': '#6f42c1',
                'accent_tertiary': '#28a745',
                'text_primary': '#212529',
                'text_secondary': '#6c757d',
                'text_muted': '#adb5bd',
                'success': '#28a745',
                'error': '#dc3545',
                'warning': '#ffc107',
                'info': '#17a2b8',
                'border': '#dee2e6'
            },
            "neon": {
                'bg_primary': '#0a0a0a',
                'bg_secondary': '#1a0a1a',
                'bg_tertiary': '#2a0a2a',
                'accent_primary': '#00ffff',
                'accent_secondary': '#ff00ff',
                'accent_tertiary': '#ffff00',
                'text_primary': '#00ff00',
                'text_secondary': '#00ffff',
                'text_muted': '#808080',
                'success': '#00ff00',
                'error': '#ff0080',
                'warning': '#ffff00',
                'info': '#00ffff',
                'border': '#ff00ff'
            },
            "professional": {
                'bg_primary': '#2c3e50',
                'bg_secondary': '#34495e',
                'bg_tertiary': '#7f8c8d',
                'accent_primary': '#3498db',
                'accent_secondary': '#e74c3c',
                'accent_tertiary': '#f39c12',
                'text_primary': '#ecf0f1',
                'text_secondary': '#bdc3c7',
                'text_muted': '#95a5a6',
                'success': '#27ae60',
                'error': '#e74c3c',
                'warning': '#f39c12',
                'info': '#3498db',
                'border': '#34495e'
            },
            "gradient": {
                'bg_primary': '#667eea',
                'bg_secondary': '#764ba2',
                'bg_tertiary': '#f093fb',
                'accent_primary': '#4facfe',
                'accent_secondary': '#00f2fe',
                'accent_tertiary': '#43e97b',
                'text_primary': '#ffffff',
                'text_secondary': '#f8f9fa',
                'text_muted': '#e9ecef',
                'success': '#43e97b',
                'error': '#ff6b6b',
                'warning': '#feca57',
                'info': '#48dbfb',
                'border': '#764ba2'
            }
        }
    
    def init_database(self):
        """Initialize SQLite database for advanced features"""
        self.conn = sqlite3.connect('sms_tool.db')
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                phone TEXT UNIQUE,
                email TEXT,
                group_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                content TEXT,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS scheduled_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipients TEXT,
                message TEXT,
                scheduled_time TIMESTAMP,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                provider TEXT,
                total_sent INTEGER,
                delivered INTEGER,
                failed INTEGER,
                cost REAL,
                date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def setup_styles(self):
        """Setup custom ttk styles with current theme"""
        style = ttk.Style()
        
        # Configure main frame style
        style.configure('Main.TFrame', 
                       background=self.colors['bg_primary'])
        
        # Configure label frame style
        style.configure('Card.TLabelframe', 
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       relief='solid')
        
        style.configure('Card.TLabelframe.Label',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['accent_primary'],
                       font=('Segoe UI', 11, 'bold'))
        
        # Configure button styles
        style.configure('Primary.TButton',
                       background=self.colors['accent_primary'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9, 'bold'),
                       borderwidth=0,
                       relief='flat',
                       focuscolor='none')
        
        style.configure('Secondary.TButton',
                       background=self.colors['accent_secondary'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9, 'bold'),
                       borderwidth=0,
                       relief='flat',
                       focuscolor='none')
        
        style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9, 'bold'),
                       borderwidth=0,
                       relief='flat',
                       focuscolor='none')
        
        style.configure('Warning.TButton',
                       background=self.colors['warning'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9, 'bold'),
                       borderwidth=0,
                       relief='flat',
                       focuscolor='none')
        
        # Configure label styles
        style.configure('Primary.TLabel',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9))
        
        style.configure('Secondary.TLabel',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_secondary'],
                       font=('Segoe UI', 9))
        
        style.configure('Accent.TLabel',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['accent_primary'],
                       font=('Segoe UI', 9, 'bold'))
        
        # Configure entry styles
        style.configure('Modern.TEntry',
                       fieldbackground=self.colors['bg_tertiary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       insertcolor=self.colors['accent_primary'],
                       relief='solid')
        
        # Configure combobox styles
        style.configure('Modern.TCombobox',
                       fieldbackground=self.colors['bg_tertiary'],
                       foreground=self.colors['text_primary'],
                       background=self.colors['bg_secondary'],
                       borderwidth=1)
        
        # Configure treeview styles
        style.configure('Modern.Treeview',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_secondary'],
                       borderwidth=1)
        
        style.configure('Modern.Treeview.Heading',
                       background=self.colors['accent_primary'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 9, 'bold'))
        
        # Configure progressbar style
        style.configure('Modern.Horizontal.TProgressbar',
                       background=self.colors['accent_primary'],
                       troughcolor=self.colors['bg_tertiary'],
                       borderwidth=0,
                       lightcolor=self.colors['accent_primary'],
                       darkcolor=self.colors['accent_primary'])
        
        # Configure notebook style
        style.configure('Modern.TNotebook',
                       background=self.colors['bg_primary'],
                       borderwidth=0)
        
        style.configure('Modern.TNotebook.Tab',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_secondary'],
                       padding=[20, 10],
                       font=('Segoe UI', 10))
        
        # Map button hover effects
        style.map('Primary.TButton',
                 background=[('active', self.colors['accent_secondary'])])
        
        style.map('Secondary.TButton',
                 background=[('active', self.colors['accent_tertiary'])])
        
        style.map('Modern.TNotebook.Tab',
                 background=[('selected', self.colors['accent_primary'])],
                 foreground=[('selected', self.colors['text_primary'])])
    
    def create_modern_ui(self):
        """Create modern tabbed interface"""
        # Main container with padding
        main_container = ttk.Frame(self.root, style='Main.TFrame', padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Top toolbar
        self.create_toolbar(main_container)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_container, style='Modern.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_sms_tab()
        self.create_contacts_tab()
        self.create_templates_tab()
        self.create_scheduling_tab()
        self.create_analytics_tab()
        self.create_settings_tab()
    
    def create_toolbar(self, parent):
        """Create top toolbar with theme switcher and quick actions"""
        toolbar = ttk.Frame(parent, style='Main.TFrame')
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        # Left side - Logo and title
        title_frame = ttk.Frame(toolbar, style='Main.TFrame')
        title_frame.pack(side=tk.LEFT)
        
        title_label = tk.Label(title_frame, 
                              text="🚀 Advanced SMS Tool", 
                              font=('Segoe UI', 16, 'bold'),
                              fg=self.colors['accent_primary'],
                              bg=self.colors['bg_primary'])
        title_label.pack(side=tk.LEFT)
        
        # Right side - Controls
        controls_frame = ttk.Frame(toolbar, style='Main.TFrame')
        controls_frame.pack(side=tk.RIGHT)
        
        # Theme switcher
        ttk.Label(controls_frame, text="Theme:", style='Secondary.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        self.theme_var = tk.StringVar(value=self.current_theme)
        theme_combo = ttk.Combobox(controls_frame, textvariable=self.theme_var, 
                                  values=list(self.themes.keys()), state="readonly", 
                                  width=12, style='Modern.TCombobox')
        theme_combo.pack(side=tk.LEFT, padx=(0, 10))
        theme_combo.bind("<<ComboboxSelected>>", self.change_theme)
        
        # Quick action buttons
        ttk.Button(controls_frame, text="📊 Analytics", command=self.show_analytics, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="⚙️ Settings", command=self.show_settings, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="❓ Help", command=self.show_help, 
                  style='Success.TButton').pack(side=tk.LEFT)
    
    def change_theme(self, event=None):
        """Change application theme"""
        new_theme = self.theme_var.get()
        if new_theme != self.current_theme:
            self.current_theme = new_theme
            self.colors = self.themes[self.current_theme]
            self.root.configure(bg=self.colors['bg_primary'])
            self.setup_styles()
            self.refresh_ui_colors()
            self.log_message(f"Theme changed to {new_theme.title()}")
    
    def refresh_ui_colors(self):
        """Refresh UI colors after theme change"""
        # This would need to be implemented to update all widget colors
        # For now, we'll just update the main window
        self.root.configure(bg=self.colors['bg_primary'])
    
    def create_dashboard_tab(self):
        """Create dashboard tab with overview"""
        dashboard_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        
        # Dashboard content
        self.create_dashboard_content(dashboard_frame)
    
    def create_dashboard_content(self, parent):
        """Create dashboard content with stats and charts"""
        # Stats cards
        stats_frame = ttk.Frame(parent, style='Main.TFrame')
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Create stat cards
        self.create_stat_card(stats_frame, "Total SMS Sent", "0", "📱", 0, 0)
        self.create_stat_card(stats_frame, "Delivered", "0", "✅", 0, 1)
        self.create_stat_card(stats_frame, "Failed", "0", "❌", 0, 2)
        self.create_stat_card(stats_frame, "Total Cost", "$0.00", "💰", 0, 3)
        
        # Charts frame
        charts_frame = ttk.Frame(parent, style='Main.TFrame')
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create charts
        self.create_analytics_charts(charts_frame)
    
    def create_stat_card(self, parent, title, value, icon, row, col):
        """Create a statistics card"""
        card = ttk.LabelFrame(parent, text=f"{icon} {title}", style='Card.TLabelframe', padding="15")
        card.grid(row=row, column=col, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        value_label = tk.Label(card, text=value, font=('Segoe UI', 24, 'bold'),
                              fg=self.colors['accent_primary'], bg=self.colors['bg_secondary'])
        value_label.pack()
        
        # Store reference for updates
        if not hasattr(self, 'stat_cards'):
            self.stat_cards = {}
        self.stat_cards[title.lower().replace(' ', '_')] = value_label
    
    def create_analytics_charts(self, parent):
        """Create analytics charts"""
        # Chart frame
        chart_frame = ttk.LabelFrame(parent, text="📈 Analytics", style='Card.TLabelframe', padding="10")
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create matplotlib figure
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 5))
        self.fig.patch.set_facecolor(self.colors['bg_secondary'])
        
        # Configure chart colors
        self.ax1.set_facecolor(self.colors['bg_secondary'])
        self.ax2.set_facecolor(self.colors['bg_secondary'])
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.fig, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initial empty charts
        self.update_analytics_charts()
    
    def update_analytics_charts(self):
        """Update analytics charts with data"""
        # Clear previous plots
        self.ax1.clear()
        self.ax2.clear()
        
        # Sample data (replace with real data)
        providers = ['ClickSend', 'Twilio', 'TextMagic', 'MessageBird']
        sent = [150, 200, 100, 75]
        delivered = [145, 195, 95, 70]
        
        # Chart 1: SMS by Provider
        self.ax1.bar(providers, sent, color=self.colors['accent_primary'], alpha=0.7)
        self.ax1.set_title('SMS Sent by Provider', color=self.colors['text_primary'])
        self.ax1.set_ylabel('Messages Sent', color=self.colors['text_primary'])
        self.ax1.tick_params(colors=self.colors['text_primary'])
        
        # Chart 2: Delivery Rate
        delivery_rates = [d/s*100 for d, s in zip(delivered, sent)]
        self.ax2.bar(providers, delivery_rates, color=self.colors['success'], alpha=0.7)
        self.ax2.set_title('Delivery Rate by Provider', color=self.colors['text_primary'])
        self.ax2.set_ylabel('Delivery Rate (%)', color=self.colors['text_primary'])
        self.ax2.tick_params(colors=self.colors['text_primary'])
        
        # Update canvas
        self.canvas.draw()
    
    def create_sms_tab(self):
        """Create SMS sending tab"""
        sms_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(sms_frame, text="📱 SMS")
        
        # Provider configuration
        provider_frame = ttk.LabelFrame(sms_frame, text="🔧 Provider Configuration", style='Card.TLabelframe', padding="10")
        provider_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Provider selection
        provider_select_frame = ttk.Frame(provider_frame, style='Main.TFrame')
        provider_select_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(provider_select_frame, text="SMS Provider:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.api_provider_var = tk.StringVar(value="ClickSend")
        provider_combo = ttk.Combobox(provider_select_frame, textvariable=self.api_provider_var, 
                                     values=list(SMS_PROVIDERS.keys()), state="readonly", 
                                     width=20, style='Modern.TCombobox')
        provider_combo.pack(side=tk.LEFT, padx=(0, 10))
        provider_combo.bind("<<ComboboxSelected>>", self.on_api_provider_change)
        
        ttk.Button(provider_select_frame, text="Test Connection", command=self.test_connection, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(provider_select_frame, text="Save Credentials", command=self.save_credentials, 
                  style='Secondary.TButton').pack(side=tk.LEFT)
        
        # Credentials frame
        self.credentials_frame = ttk.Frame(provider_frame, style='Main.TFrame')
        self.credentials_frame.pack(fill=tk.X)
        
        # SMS composition
        compose_frame = ttk.LabelFrame(sms_frame, text="✍️ Compose SMS", style='Card.TLabelframe', padding="10")
        compose_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Message composition
        ttk.Label(compose_frame, text="From Name:", style='Accent.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.from_name_var = tk.StringVar(value="SMS Tool")
        ttk.Entry(compose_frame, textvariable=self.from_name_var, width=30, style='Modern.TEntry').grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        ttk.Label(compose_frame, text="Message:", style='Accent.TLabel').grid(row=1, column=0, sticky=tk.NW, pady=(10, 0))
        self.message_text = scrolledtext.ScrolledText(compose_frame, height=6, width=60, 
                                                    bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                                    insertbackground=self.colors['accent_primary'],
                                                    selectbackground=self.colors['accent_secondary'])
        self.message_text.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0), padx=(10, 0))
        
        # Recipients
        recipients_frame = ttk.Frame(compose_frame, style='Main.TFrame')
        recipients_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        recipients_frame.columnconfigure(1, weight=1)
        
        ttk.Label(recipients_frame, text="Recipients:", style='Accent.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.recipients_text = scrolledtext.ScrolledText(recipients_frame, height=4, width=50,
                                                       bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                                       insertbackground=self.colors['accent_primary'],
                                                       selectbackground=self.colors['accent_secondary'])
        self.recipients_text.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Recipient buttons
        recipient_buttons = ttk.Frame(recipients_frame, style='Main.TFrame')
        recipient_buttons.grid(row=0, column=2, sticky=tk.NW)
        
        ttk.Button(recipient_buttons, text="📁 Load CSV", command=self.load_csv_recipients, 
                  style='Primary.TButton').pack(fill=tk.X, pady=(0, 5))
        ttk.Button(recipient_buttons, text="👥 Use Contacts", command=self.use_contacts, 
                  style='Secondary.TButton').pack(fill=tk.X, pady=(0, 5))
        ttk.Button(recipient_buttons, text="📋 Use Templates", command=self.use_template, 
                  style='Success.TButton').pack(fill=tk.X)
        
        # Send buttons
        send_frame = ttk.Frame(compose_frame, style='Main.TFrame')
        send_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(send_frame, text="🧪 Send Test SMS", command=self.send_test_sms, 
                  style='Warning.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(send_frame, text="📤 Send Bulk SMS", command=self.send_bulk_sms, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(send_frame, text="⏰ Schedule SMS", command=self.schedule_sms, 
                  style='Secondary.TButton').pack(side=tk.LEFT)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(compose_frame, variable=self.progress_var, maximum=100, 
                                           style='Modern.Horizontal.TProgressbar')
        self.progress_bar.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Initialize provider
        self.on_api_provider_change()
    
    def create_contacts_tab(self):
        """Create contacts management tab"""
        contacts_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(contacts_frame, text="👥 Contacts")
        
        # Contact management
        contact_mgmt_frame = ttk.LabelFrame(contacts_frame, text="👤 Add Contact", style='Card.TLabelframe', padding="10")
        contact_mgmt_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Contact form
        form_frame = ttk.Frame(contact_mgmt_frame, style='Main.TFrame')
        form_frame.pack(fill=tk.X)
        
        ttk.Label(form_frame, text="Name:", style='Accent.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.contact_name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.contact_name_var, width=25, style='Modern.TEntry').grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(form_frame, text="Phone:", style='Accent.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.contact_phone_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.contact_phone_var, width=25, style='Modern.TEntry').grid(row=0, column=3, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(form_frame, text="Group:", style='Accent.TLabel').grid(row=0, column=4, sticky=tk.W, padx=(0, 10))
        self.contact_group_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.contact_group_var, width=20, style='Modern.TEntry').grid(row=0, column=5, sticky=tk.W)
        
        # Contact buttons
        contact_buttons = ttk.Frame(contact_mgmt_frame, style='Main.TFrame')
        contact_buttons.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(contact_buttons, text="➕ Add Contact", command=self.add_contact, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons, text="📁 Import CSV", command=self.import_contacts_csv, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons, text="💾 Export CSV", command=self.export_contacts_csv, 
                  style='Success.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons, text="🗑️ Delete Selected", command=self.delete_selected_contacts, 
                  style='Warning.TButton').pack(side=tk.LEFT)
        
        # Contacts list
        contacts_list_frame = ttk.LabelFrame(contacts_frame, text="📋 Contacts List", style='Card.TLabelframe', padding="10")
        contacts_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Search and filter
        search_frame = ttk.Frame(contacts_list_frame, style='Main.TFrame')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="🔍 Search:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.contact_search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.contact_search_var, width=30, style='Modern.TEntry')
        search_entry.pack(side=tk.LEFT, padx=(0, 20))
        search_entry.bind('<KeyRelease>', self.filter_contacts)
        
        ttk.Label(search_frame, text="Group:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.contact_filter_var = tk.StringVar()
        filter_combo = ttk.Combobox(search_frame, textvariable=self.contact_filter_var, 
                                   state="readonly", width=15, style='Modern.TCombobox')
        filter_combo.pack(side=tk.LEFT)
        filter_combo.bind("<<ComboboxSelected>>", self.filter_contacts)
        
        # Contacts treeview
        columns = ('Name', 'Phone', 'Group', 'Added')
        self.contacts_tree = ttk.Treeview(contacts_list_frame, columns=columns, show='headings', 
                                         height=15, style='Modern.Treeview')
        
        for col in columns:
            self.contacts_tree.heading(col, text=col)
            self.contacts_tree.column(col, width=150)
        
        # Scrollbar for contacts
        contacts_scrollbar = ttk.Scrollbar(contacts_list_frame, orient=tk.VERTICAL, command=self.contacts_tree.yview)
        self.contacts_tree.configure(yscrollcommand=contacts_scrollbar.set)
        
        self.contacts_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        contacts_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load contacts
        self.load_contacts_to_tree()
    
    def create_templates_tab(self):
        """Create templates management tab"""
        templates_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(templates_frame, text="📝 Templates")
        
        # Template management
        template_mgmt_frame = ttk.LabelFrame(templates_frame, text="📝 Template Management", style='Card.TLabelframe', padding="10")
        template_mgmt_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Template form
        form_frame = ttk.Frame(template_mgmt_frame, style='Main.TFrame')
        form_frame.pack(fill=tk.X)
        
        ttk.Label(form_frame, text="Name:", style='Accent.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.template_name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.template_name_var, width=25, style='Modern.TEntry').grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(form_frame, text="Category:", style='Accent.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.template_category_var = tk.StringVar()
        category_combo = ttk.Combobox(form_frame, textvariable=self.template_category_var, 
                                     values=["General", "Marketing", "Notification", "Reminder", "Custom"], 
                                     state="readonly", width=15, style='Modern.TCombobox')
        category_combo.grid(row=0, column=3, sticky=tk.W)
        
        # Template content
        ttk.Label(template_mgmt_frame, text="Content:", style='Accent.TLabel').pack(anchor=tk.W, pady=(10, 5))
        self.template_content_text = scrolledtext.ScrolledText(template_mgmt_frame, height=6, width=80, 
                                                              bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                                              insertbackground=self.colors['accent_primary'],
                                                              selectbackground=self.colors['accent_secondary'])
        self.template_content_text.pack(fill=tk.X, pady=(0, 10))
        
        # Template buttons
        template_buttons = ttk.Frame(template_mgmt_frame, style='Main.TFrame')
        template_buttons.pack(fill=tk.X)
        
        ttk.Button(template_buttons, text="💾 Save Template", command=self.save_template, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(template_buttons, text="🔄 Use Template", command=self.use_selected_template, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(template_buttons, text="✏️ Edit Template", command=self.edit_template, 
                  style='Success.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(template_buttons, text="🗑️ Delete Template", command=self.delete_template, 
                  style='Warning.TButton').pack(side=tk.LEFT)
        
        # Templates list
        templates_list_frame = ttk.LabelFrame(templates_frame, text="📋 Templates List", style='Card.TLabelframe', padding="10")
        templates_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Templates treeview
        template_columns = ('Name', 'Category', 'Content Preview', 'Created')
        self.templates_tree = ttk.Treeview(templates_list_frame, columns=template_columns, show='headings', 
                                          height=12, style='Modern.Treeview')
        
        for col in template_columns:
            self.templates_tree.heading(col, text=col)
            self.templates_tree.column(col, width=200)
        
        # Scrollbar for templates
        templates_scrollbar = ttk.Scrollbar(templates_list_frame, orient=tk.VERTICAL, command=self.templates_tree.yview)
        self.templates_tree.configure(yscrollcommand=templates_scrollbar.set)
        
        self.templates_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        templates_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load templates
        self.load_templates_to_tree()
    
    def create_scheduling_tab(self):
        """Create SMS scheduling tab"""
        scheduling_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(scheduling_frame, text="⏰ Scheduling")
        
        # Schedule SMS
        schedule_frame = ttk.LabelFrame(scheduling_frame, text="⏰ Schedule SMS", style='Card.TLabelframe', padding="10")
        schedule_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Schedule form
        form_frame = ttk.Frame(schedule_frame, style='Main.TFrame')
        form_frame.pack(fill=tk.X)
        
        ttk.Label(form_frame, text="Schedule Date:", style='Accent.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.schedule_date_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.schedule_date_var, width=15, style='Modern.TEntry').grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(form_frame, text="Schedule Time:", style='Accent.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.schedule_time_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.schedule_time_var, width=15, style='Modern.TEntry').grid(row=0, column=3, sticky=tk.W, padx=(0, 20))
        
        ttk.Button(form_frame, text="📅 Pick Date", command=self.pick_date, 
                  style='Primary.TButton').grid(row=0, column=4, padx=(0, 10))
        ttk.Button(form_frame, text="🕐 Pick Time", command=self.pick_time, 
                  style='Secondary.TButton').grid(row=0, column=5)
        
        # Scheduled messages list
        scheduled_list_frame = ttk.LabelFrame(scheduling_frame, text="📋 Scheduled Messages", style='Card.TLabelframe', padding="10")
        scheduled_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Scheduled messages treeview
        scheduled_columns = ('Scheduled Time', 'Recipients', 'Message Preview', 'Status')
        self.scheduled_tree = ttk.Treeview(scheduled_list_frame, columns=scheduled_columns, show='headings', 
                                          height=15, style='Modern.Treeview')
        
        for col in scheduled_columns:
            self.scheduled_tree.heading(col, text=col)
            self.scheduled_tree.column(col, width=200)
        
        # Scrollbar for scheduled messages
        scheduled_scrollbar = ttk.Scrollbar(scheduled_list_frame, orient=tk.VERTICAL, command=self.scheduled_tree.yview)
        self.scheduled_tree.configure(yscrollcommand=scheduled_scrollbar.set)
        
        self.scheduled_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scheduled_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load scheduled messages
        self.load_scheduled_messages()
    
    def create_analytics_tab(self):
        """Create analytics tab"""
        analytics_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(analytics_frame, text="📊 Analytics")
        
        # Analytics content
        self.create_analytics_content(analytics_frame)
    
    def create_analytics_content(self, parent):
        """Create analytics content with detailed charts"""
        # Analytics controls
        controls_frame = ttk.Frame(parent, style='Main.TFrame')
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(controls_frame, text="Date Range:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.analytics_date_range = tk.StringVar(value="Last 7 days")
        date_combo = ttk.Combobox(controls_frame, textvariable=self.analytics_date_range, 
                                 values=["Last 7 days", "Last 30 days", "Last 3 months", "All time"], 
                                 state="readonly", width=15, style='Modern.TCombobox')
        date_combo.pack(side=tk.LEFT, padx=(0, 20))
        date_combo.bind("<<ComboboxSelected>>", self.update_analytics)
        
        ttk.Button(controls_frame, text="🔄 Refresh", command=self.update_analytics, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(controls_frame, text="📊 Export Report", command=self.export_analytics, 
                  style='Secondary.TButton').pack(side=tk.LEFT)
        
        # Analytics charts
        self.create_detailed_analytics_charts(parent)
    
    def create_detailed_analytics_charts(self, parent):
        """Create detailed analytics charts"""
        # Charts frame
        charts_frame = ttk.Frame(parent, style='Main.TFrame')
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create detailed matplotlib figure
        self.analytics_fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        self.analytics_fig.patch.set_facecolor(self.colors['bg_secondary'])
        
        # Configure chart colors
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.set_facecolor(self.colors['bg_secondary'])
        
        # Create canvas
        self.analytics_canvas = FigureCanvasTkAgg(self.analytics_fig, charts_frame)
        self.analytics_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initial charts
        self.update_detailed_analytics()
    
    def create_settings_tab(self):
        """Create settings tab"""
        settings_frame = ttk.Frame(self.notebook, style='Main.TFrame')
        self.notebook.add(settings_frame, text="⚙️ Settings")
        
        # Settings content
        self.create_settings_content(settings_frame)
    
    def create_settings_content(self, parent):
        """Create settings content"""
        # General settings
        general_frame = ttk.LabelFrame(parent, text="🔧 General Settings", style='Card.TLabelframe', padding="10")
        general_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Theme settings
        theme_frame = ttk.Frame(general_frame, style='Main.TFrame')
        theme_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(theme_frame, text="Theme:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.settings_theme_var = tk.StringVar(value=self.current_theme)
        settings_theme_combo = ttk.Combobox(theme_frame, textvariable=self.settings_theme_var, 
                                           values=list(self.themes.keys()), state="readonly", 
                                           width=15, style='Modern.TCombobox')
        settings_theme_combo.pack(side=tk.LEFT, padx=(0, 20))
        settings_theme_combo.bind("<<ComboboxSelected>>", self.change_theme)
        
        # Notification settings
        notification_frame = ttk.Frame(general_frame, style='Main.TFrame')
        notification_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.notifications_enabled = tk.BooleanVar(value=True)
        ttk.Checkbutton(notification_frame, text="Enable Desktop Notifications", 
                       variable=self.notifications_enabled, style='Primary.TCheckbutton').pack(side=tk.LEFT)
        
        # Auto-save settings
        autosave_frame = ttk.Frame(general_frame, style='Main.TFrame')
        autosave_frame.pack(fill=tk.X)
        
        self.autosave_enabled = tk.BooleanVar(value=True)
        ttk.Checkbutton(autosave_frame, text="Auto-save Contacts and Templates", 
                       variable=self.autosave_enabled, style='Primary.TCheckbutton').pack(side=tk.LEFT)
        
        # Provider settings
        provider_frame = ttk.LabelFrame(parent, text="📡 Provider Settings", style='Card.TLabelframe', padding="10")
        provider_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Default provider
        default_provider_frame = ttk.Frame(provider_frame, style='Main.TFrame')
        default_provider_frame.pack(fill=tk.X)
        
        ttk.Label(default_provider_frame, text="Default Provider:", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.default_provider_var = tk.StringVar(value="ClickSend")
        default_provider_combo = ttk.Combobox(default_provider_frame, textvariable=self.default_provider_var, 
                                             values=list(SMS_PROVIDERS.keys()), state="readonly", 
                                             width=20, style='Modern.TCombobox')
        default_provider_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        # Rate limiting
        rate_limit_frame = ttk.Frame(provider_frame, style='Main.TFrame')
        rate_limit_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(rate_limit_frame, text="Rate Limit (SMS per minute):", style='Accent.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.rate_limit_var = tk.StringVar(value="60")
        ttk.Entry(rate_limit_frame, textvariable=self.rate_limit_var, width=10, style='Modern.TEntry').pack(side=tk.LEFT)
        
        # About section
        about_frame = ttk.LabelFrame(parent, text="ℹ️ About", style='Card.TLabelframe', padding="10")
        about_frame.pack(fill=tk.X, padx=10, pady=5)
        
        about_text = """
🚀 Advanced SMS Bulk Tool v2.0
Developed by Genius

Features:
• 8+ SMS Provider Support
• Modern UI with Multiple Themes
• Bulk SMS with Scheduling
• Contact & Template Management
• Real-time Analytics
• Database Integration

© 2024 - All Rights Reserved
        """
        
        about_label = tk.Label(about_frame, text=about_text, justify=tk.LEFT,
                              fg=self.colors['text_secondary'], bg=self.colors['bg_secondary'],
                              font=('Segoe UI', 9))
        about_label.pack(anchor=tk.W)
    
    def add_watermark(self):
        """Add watermark to the application"""
        watermark_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        watermark_frame.place(relx=1.0, rely=1.0, anchor='se', x=-10, y=-10)
        
        watermark_label = tk.Label(watermark_frame, 
                                 text="Developed by Genius",
                                 font=('Segoe UI', 8, 'italic'),
                                 fg=self.colors['text_secondary'],
                                 bg=self.colors['bg_primary'])
        watermark_label.pack()
    
    # Advanced Methods
    def start_background_tasks(self):
        """Start background tasks for scheduling and monitoring"""
        # Start scheduled message checker
        self.check_scheduled_messages()
        
        # Schedule periodic checks
        self.root.after(60000, self.check_scheduled_messages)  # Check every minute
    
    def check_scheduled_messages(self):
        """Check for scheduled messages that need to be sent"""
        try:
            current_time = datetime.now()
            self.cursor.execute("""
                SELECT * FROM scheduled_messages 
                WHERE scheduled_time <= ? AND status = 'pending'
            """, (current_time,))
            
            pending_messages = self.cursor.fetchall()
            
            for message in pending_messages:
                # Send the scheduled message
                self.send_scheduled_message(message)
                
        except Exception as e:
            self.log_message(f"Error checking scheduled messages: {str(e)}")
        
        # Schedule next check
        self.root.after(60000, self.check_scheduled_messages)
    
    def send_scheduled_message(self, message_data):
        """Send a scheduled message"""
        try:
            # Update status to sending
            self.cursor.execute("""
                UPDATE scheduled_messages 
                SET status = 'sending' 
                WHERE id = ?
            """, (message_data[0],))
            self.conn.commit()
            
            # Parse recipients and send
            recipients = json.loads(message_data[1])
            result = self.current_api.send_bulk_sms(
                recipients=recipients,
                message=message_data[2],
                from_name=self.from_name_var.get()
            )
            
            # Update status based on result
            if "error" in result:
                status = "failed"
            else:
                status = "sent"
            
            self.cursor.execute("""
                UPDATE scheduled_messages 
                SET status = ? 
                WHERE id = ?
            """, (status, message_data[0]))
            self.conn.commit()
            
            self.log_message(f"Scheduled message {message_data[0]} {status}")
            
        except Exception as e:
            self.log_message(f"Error sending scheduled message: {str(e)}")
    
    def schedule_sms(self):
        """Schedule SMS for future delivery"""
        if not self.current_api:
            messagebox.showerror("Error", "Please test connection first")
            return
        
        message = self.message_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message")
            return
        
        recipients_text = self.recipients_text.get("1.0", tk.END).strip()
        if not recipients_text:
            messagebox.showerror("Error", "Please enter recipients")
            return
        
        # Parse recipients
        recipients = []
        for line in recipients_text.split('\n'):
            line = line.strip()
            if line:
                if ',' in line:
                    parts = line.split(',', 1)
                    recipients.append({
                        'name': parts[0].strip(),
                        'phone': parts[1].strip()
                    })
                else:
                    recipients.append({
                        'name': '',
                        'phone': line.strip()
                    })
        
        if not recipients:
            messagebox.showerror("Error", "No valid recipients found")
            return
        
        # Get schedule time
        schedule_date = self.schedule_date_var.get()
        schedule_time = self.schedule_time_var.get()
        
        if not schedule_date or not schedule_time:
            messagebox.showerror("Error", "Please select schedule date and time")
            return
        
        try:
            scheduled_datetime = datetime.strptime(f"{schedule_date} {schedule_time}", "%Y-%m-%d %H:%M")
            
            if scheduled_datetime <= datetime.now():
                messagebox.showerror("Error", "Schedule time must be in the future")
                return
            
            # Save to database
            self.cursor.execute("""
                INSERT INTO scheduled_messages (recipients, message, scheduled_time, status)
                VALUES (?, ?, ?, 'pending')
            """, (json.dumps(recipients), message, scheduled_datetime))
            self.conn.commit()
            
            self.log_message(f"SMS scheduled for {scheduled_datetime} to {len(recipients)} recipients")
            messagebox.showinfo("Success", f"SMS scheduled for {scheduled_datetime}")
            
            # Refresh scheduled messages list
            self.load_scheduled_messages()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid date/time format. Use YYYY-MM-DD HH:MM")
    
    def pick_date(self):
        """Open date picker dialog"""
        from tkinter import simpledialog
        date_str = simpledialog.askstring("Pick Date", "Enter date (YYYY-MM-DD):")
        if date_str:
            self.schedule_date_var.set(date_str)
    
    def pick_time(self):
        """Open time picker dialog"""
        from tkinter import simpledialog
        time_str = simpledialog.askstring("Pick Time", "Enter time (HH:MM):")
        if time_str:
            self.schedule_time_var.set(time_str)
    
    def load_scheduled_messages(self):
        """Load scheduled messages from database"""
        try:
            # Clear existing items
            for item in self.scheduled_tree.get_children():
                self.scheduled_tree.delete(item)
            
            self.cursor.execute("SELECT * FROM scheduled_messages ORDER BY scheduled_time DESC")
            messages = self.cursor.fetchall()
            
            for message in messages:
                scheduled_time = message[3]
                recipients = json.loads(message[1])
                message_preview = message[2][:50] + "..." if len(message[2]) > 50 else message[2]
                status = message[4]
                
                self.scheduled_tree.insert("", "end", values=(
                    scheduled_time,
                    len(recipients),
                    message_preview,
                    status
                ))
                
        except Exception as e:
            self.log_message(f"Error loading scheduled messages: {str(e)}")
    
    def save_template(self):
        """Save message template"""
        name = self.template_name_var.get().strip()
        content = self.template_content_text.get("1.0", tk.END).strip()
        category = self.template_category_var.get()
        
        if not name or not content:
            messagebox.showerror("Error", "Please enter template name and content")
            return
        
        try:
            self.cursor.execute("""
                INSERT INTO templates (name, content, category)
                VALUES (?, ?, ?)
            """, (name, content, category))
            self.conn.commit()
            
            self.log_message(f"Template '{name}' saved")
            messagebox.showinfo("Success", "Template saved successfully")
            
            # Clear form
            self.template_name_var.set("")
            self.template_content_text.delete("1.0", tk.END)
            self.template_category_var.set("General")
            
            # Refresh templates list
            self.load_templates_to_tree()
            
        except Exception as e:
            self.log_message(f"Error saving template: {str(e)}")
            messagebox.showerror("Error", f"Failed to save template: {str(e)}")
    
    def load_templates(self):
        """Load templates from database"""
        try:
            self.cursor.execute("SELECT * FROM templates ORDER BY created_at DESC")
            self.templates = self.cursor.fetchall()
        except Exception as e:
            self.log_message(f"Error loading templates: {str(e)}")
            self.templates = []
    
    def load_templates_to_tree(self):
        """Load templates into treeview"""
        try:
            # Clear existing items
            for item in self.templates_tree.get_children():
                self.templates_tree.delete(item)
            
            self.cursor.execute("SELECT * FROM templates ORDER BY created_at DESC")
            templates = self.cursor.fetchall()
            
            for template in templates:
                name = template[1]
                category = template[3]
                content_preview = template[2][:50] + "..." if len(template[2]) > 50 else template[2]
                created = template[4]
                
                self.templates_tree.insert("", "end", values=(
                    name, category, content_preview, created
                ))
                
        except Exception as e:
            self.log_message(f"Error loading templates to tree: {str(e)}")
    
    def use_template(self):
        """Use selected template in message"""
        selected = self.templates_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a template")
            return
        
        item = self.templates_tree.item(selected[0])
        template_name = item['values'][0]
        
        try:
            self.cursor.execute("SELECT content FROM templates WHERE name = ?", (template_name,))
            result = self.cursor.fetchone()
            
            if result:
                self.message_text.delete("1.0", tk.END)
                self.message_text.insert("1.0", result[0])
                self.log_message(f"Template '{template_name}' loaded")
            else:
                messagebox.showerror("Error", "Template not found")
                
        except Exception as e:
            self.log_message(f"Error loading template: {str(e)}")
            messagebox.showerror("Error", f"Failed to load template: {str(e)}")
    
    def use_selected_template(self):
        """Use selected template (alias for use_template)"""
        self.use_template()
    
    def edit_template(self):
        """Edit selected template"""
        selected = self.templates_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a template to edit")
            return
        
        item = self.templates_tree.item(selected[0])
        template_name = item['values'][0]
        
        try:
            self.cursor.execute("SELECT * FROM templates WHERE name = ?", (template_name,))
            result = self.cursor.fetchone()
            
            if result:
                # Load template data into form
                self.template_name_var.set(result[1])
                self.template_content_text.delete("1.0", tk.END)
                self.template_content_text.insert("1.0", result[2])
                self.template_category_var.set(result[3])
                
                self.log_message(f"Template '{template_name}' loaded for editing")
            else:
                messagebox.showerror("Error", "Template not found")
                
        except Exception as e:
            self.log_message(f"Error loading template for editing: {str(e)}")
            messagebox.showerror("Error", f"Failed to load template: {str(e)}")
    
    def delete_template(self):
        """Delete selected template"""
        selected = self.templates_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a template to delete")
            return
        
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this template?"):
            return
        
        item = self.templates_tree.item(selected[0])
        template_name = item['values'][0]
        
        try:
            self.cursor.execute("DELETE FROM templates WHERE name = ?", (template_name,))
            self.conn.commit()
            
            self.log_message(f"Template '{template_name}' deleted")
            messagebox.showinfo("Success", "Template deleted successfully")
            
            # Refresh templates list
            self.load_templates_to_tree()
            
        except Exception as e:
            self.log_message(f"Error deleting template: {str(e)}")
            messagebox.showerror("Error", f"Failed to delete template: {str(e)}")
    
    def load_contacts_to_tree(self):
        """Load contacts from database into treeview"""
        try:
            # Clear existing items
            for item in self.contacts_tree.get_children():
                self.contacts_tree.delete(item)
            
            self.cursor.execute("SELECT * FROM contacts ORDER BY created_at DESC")
            contacts = self.cursor.fetchall()
            
            for contact in contacts:
                name = contact[1] or "Unknown"
                phone = contact[2]
                group = contact[4] or "General"
                created = contact[5]
                
                self.contacts_tree.insert("", "end", values=(
                    name, phone, group, created
                ))
                
        except Exception as e:
            self.log_message(f"Error loading contacts to tree: {str(e)}")
    
    def add_contact(self):
        """Add contact to database"""
        name = self.contact_name_var.get().strip()
        phone = self.contact_phone_var.get().strip()
        group = self.contact_group_var.get().strip() or "General"
        
        if not phone:
            messagebox.showerror("Error", "Phone number is required")
            return
        
        try:
            self.cursor.execute("""
                INSERT INTO contacts (name, phone, group_name)
                VALUES (?, ?, ?)
            """, (name, phone, group))
            self.conn.commit()
            
            self.log_message(f"Contact added: {name or 'Unknown'} - {phone}")
            messagebox.showinfo("Success", "Contact added successfully")
            
            # Clear form
            self.contact_name_var.set("")
            self.contact_phone_var.set("")
            self.contact_group_var.set("")
            
            # Refresh contacts list
            self.load_contacts_to_tree()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Contact with this phone number already exists")
        except Exception as e:
            self.log_message(f"Error adding contact: {str(e)}")
            messagebox.showerror("Error", f"Failed to add contact: {str(e)}")
    
    def filter_contacts(self, event=None):
        """Filter contacts based on search and group"""
        search_term = self.contact_search_var.get().lower()
        group_filter = self.contact_filter_var.get()
        
        # Clear existing items
        for item in self.contacts_tree.get_children():
            self.contacts_tree.delete(item)
        
        try:
            query = "SELECT * FROM contacts WHERE 1=1"
            params = []
            
            if search_term:
                query += " AND (name LIKE ? OR phone LIKE ?)"
                params.extend([f"%{search_term}%", f"%{search_term}%"])
            
            if group_filter:
                query += " AND group_name = ?"
                params.append(group_filter)
            
            query += " ORDER BY created_at DESC"
            
            self.cursor.execute(query, params)
            contacts = self.cursor.fetchall()
            
            for contact in contacts:
                name = contact[1] or "Unknown"
                phone = contact[2]
                group = contact[4] or "General"
                created = contact[5]
                
                self.contacts_tree.insert("", "end", values=(
                    name, phone, group, created
                ))
                
        except Exception as e:
            self.log_message(f"Error filtering contacts: {str(e)}")
    
    def import_contacts_csv(self):
        """Import contacts from CSV file"""
        file_path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                imported_count = 0
                
                for row in reader:
                    name = row.get('name', '').strip()
                    phone = row.get('phone', '').strip()
                    group = row.get('group', 'Imported').strip()
                    
                    if phone:
                        try:
                            self.cursor.execute("""
                                INSERT INTO contacts (name, phone, group_name)
                                VALUES (?, ?, ?)
                            """, (name, phone, group))
                            imported_count += 1
                        except sqlite3.IntegrityError:
                            # Skip duplicate phone numbers
                            continue
                
                self.conn.commit()
                self.log_message(f"Imported {imported_count} contacts from CSV")
                messagebox.showinfo("Success", f"Imported {imported_count} contacts from CSV")
                
                # Refresh contacts list
                self.load_contacts_to_tree()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import CSV: {str(e)}")
            self.log_message(f"CSV import error: {str(e)}")
    
    def export_contacts_csv(self):
        """Export contacts to CSV file"""
        file_path = filedialog.asksaveasfilename(
            title="Save CSV file",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            self.cursor.execute("SELECT name, phone, group_name FROM contacts")
            contacts = self.cursor.fetchall()
            
            with open(file_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['name', 'phone', 'group'])
                
                for contact in contacts:
                    writer.writerow(contact)
            
            self.log_message(f"Exported {len(contacts)} contacts to CSV")
            messagebox.showinfo("Success", f"Exported {len(contacts)} contacts to CSV")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export CSV: {str(e)}")
            self.log_message(f"CSV export error: {str(e)}")
    
    def delete_selected_contacts(self):
        """Delete selected contacts"""
        selected = self.contacts_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select contacts to delete")
            return
        
        if not messagebox.askyesno("Confirm", f"Delete {len(selected)} selected contacts?"):
            return
        
        try:
            deleted_count = 0
            for item in selected:
                contact_data = self.contacts_tree.item(item)
                phone = contact_data['values'][1]
                
                self.cursor.execute("DELETE FROM contacts WHERE phone = ?", (phone,))
                deleted_count += 1
            
            self.conn.commit()
            self.log_message(f"Deleted {deleted_count} contacts")
            messagebox.showinfo("Success", f"Deleted {deleted_count} contacts")
            
            # Refresh contacts list
            self.load_contacts_to_tree()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete contacts: {str(e)}")
            self.log_message(f"Error deleting contacts: {str(e)}")
    
    def update_analytics(self, event=None):
        """Update analytics with current data"""
        try:
            # Update dashboard charts
            self.update_analytics_charts()
            
            # Update detailed analytics
            self.update_detailed_analytics()
            
            self.log_message("Analytics updated")
            
        except Exception as e:
            self.log_message(f"Error updating analytics: {str(e)}")
    
    def update_detailed_analytics(self):
        """Update detailed analytics charts"""
        try:
            # Clear previous plots
            self.ax1.clear()
            self.ax2.clear()
            self.ax3.clear()
            self.ax4.clear()
            
            # Sample data (replace with real data from database)
            providers = ['ClickSend', 'Twilio', 'TextMagic', 'MessageBird']
            sent = [150, 200, 100, 75]
            delivered = [145, 195, 95, 70]
            failed = [5, 5, 5, 5]
            costs = [15.50, 20.00, 10.00, 7.50]
            
            # Chart 1: SMS Volume by Provider
            self.ax1.bar(providers, sent, color=self.colors['accent_primary'], alpha=0.7)
            self.ax1.set_title('SMS Volume by Provider', color=self.colors['text_primary'])
            self.ax1.set_ylabel('Messages Sent', color=self.colors['text_primary'])
            self.ax1.tick_params(colors=self.colors['text_primary'])
            
            # Chart 2: Delivery Rate
            delivery_rates = [d/s*100 for d, s in zip(delivered, sent)]
            self.ax2.bar(providers, delivery_rates, color=self.colors['success'], alpha=0.7)
            self.ax2.set_title('Delivery Rate by Provider', color=self.colors['text_primary'])
            self.ax2.set_ylabel('Delivery Rate (%)', color=self.colors['text_primary'])
            self.ax2.tick_params(colors=self.colors['text_primary'])
            
            # Chart 3: Cost Analysis
            self.ax3.bar(providers, costs, color=self.colors['warning'], alpha=0.7)
            self.ax3.set_title('Cost by Provider', color=self.colors['text_primary'])
            self.ax3.set_ylabel('Cost ($)', color=self.colors['text_primary'])
            self.ax3.tick_params(colors=self.colors['text_primary'])
            
            # Chart 4: Success vs Failure
            x = range(len(providers))
            width = 0.35
            
            self.ax4.bar([i - width/2 for i in x], delivered, width, label='Delivered', 
                        color=self.colors['success'], alpha=0.7)
            self.ax4.bar([i + width/2 for i in x], failed, width, label='Failed', 
                        color=self.colors['error'], alpha=0.7)
            
            self.ax4.set_title('Delivered vs Failed', color=self.colors['text_primary'])
            self.ax4.set_ylabel('Messages', color=self.colors['text_primary'])
            self.ax4.set_xticks(x)
            self.ax4.set_xticklabels(providers)
            self.ax4.legend()
            self.ax4.tick_params(colors=self.colors['text_primary'])
            
            # Update canvas
            self.analytics_canvas.draw()
            
        except Exception as e:
            self.log_message(f"Error updating detailed analytics: {str(e)}")
    
    def export_analytics(self):
        """Export analytics report"""
        file_path = filedialog.asksaveasfilename(
            title="Save Analytics Report",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            # Create a new figure for export
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle('SMS Analytics Report', fontsize=16, fontweight='bold')
            
            # Add charts (same as detailed analytics)
            providers = ['ClickSend', 'Twilio', 'TextMagic', 'MessageBird']
            sent = [150, 200, 100, 75]
            delivered = [145, 195, 95, 70]
            failed = [5, 5, 5, 5]
            costs = [15.50, 20.00, 10.00, 7.50]
            
            ax1.bar(providers, sent, color='blue', alpha=0.7)
            ax1.set_title('SMS Volume by Provider')
            ax1.set_ylabel('Messages Sent')
            
            delivery_rates = [d/s*100 for d, s in zip(delivered, sent)]
            ax2.bar(providers, delivery_rates, color='green', alpha=0.7)
            ax2.set_title('Delivery Rate by Provider')
            ax2.set_ylabel('Delivery Rate (%)')
            
            ax3.bar(providers, costs, color='orange', alpha=0.7)
            ax3.set_title('Cost by Provider')
            ax3.set_ylabel('Cost ($)')
            
            x = range(len(providers))
            width = 0.35
            ax4.bar([i - width/2 for i in x], delivered, width, label='Delivered', color='green', alpha=0.7)
            ax4.bar([i + width/2 for i in x], failed, width, label='Failed', color='red', alpha=0.7)
            ax4.set_title('Delivered vs Failed')
            ax4.set_ylabel('Messages')
            ax4.set_xticks(x)
            ax4.set_xticklabels(providers)
            ax4.legend()
            
            plt.tight_layout()
            plt.savefig(file_path, format='pdf', bbox_inches='tight')
            plt.close()
            
            self.log_message("Analytics report exported")
            messagebox.showinfo("Success", "Analytics report exported successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")
            self.log_message(f"Export error: {str(e)}")
    
    def show_analytics(self):
        """Show analytics tab"""
        self.notebook.select(5)  # Analytics tab index
    
    def show_settings(self):
        """Show settings tab"""
        self.notebook.select(6)  # Settings tab index
    
    def show_help(self):
        """Show help dialog"""
        help_text = """
🚀 Advanced SMS Bulk Tool - Help

📱 SMS Sending:
• Select your SMS provider and enter credentials
• Test connection before sending
• Compose your message and add recipients
• Use templates for quick message creation
• Schedule messages for future delivery

👥 Contact Management:
• Add contacts with names, phones, and groups
• Import/export contacts from CSV files
• Search and filter contacts
• Organize contacts by groups

📝 Templates:
• Create reusable message templates
• Categorize templates for easy access
• Use variables in templates (coming soon)

⏰ Scheduling:
• Schedule SMS for future delivery
• View and manage scheduled messages
• Automatic sending at scheduled times

📊 Analytics:
• View delivery statistics
• Cost analysis by provider
• Performance charts and reports
• Export analytics data

⚙️ Settings:
• Change themes (Dark, Light, Neon, Professional, Gradient)
• Configure notifications
• Set default provider
• Adjust rate limits

For more help, visit the documentation or contact support.
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Help - Advanced SMS Tool")
        help_window.geometry("600x500")
        help_window.configure(bg=self.colors['bg_primary'])
        
        help_text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, 
                                                   bg=self.colors['bg_secondary'], 
                                                   fg=self.colors['text_primary'],
                                                   font=('Segoe UI', 10))
        help_text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        help_text_widget.insert(tk.END, help_text)
        help_text_widget.config(state=tk.DISABLED)
        
        ttk.Button(help_window, text="Close", command=help_window.destroy, 
                  style='Primary.TButton').pack(pady=10)
    
    # Legacy methods for backward compatibility
    def create_widgets(self):
        """Legacy method - now handled by create_modern_ui"""
        pass
        
    def log_message(self, message: str):
        """Add message to log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        # Try to add to log text widget if it exists
        try:
            if hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, log_entry)
                self.log_text.see(tk.END)
        except:
            pass
        
        # Also print to console
        print(log_entry.strip())
        self.root.update_idletasks()
    
    def on_api_provider_change(self, event=None):
        """Handle API provider selection change"""
        provider = self.api_provider_var.get()
        
        # Clear existing credential fields
        for widget in self.credentials_frame.winfo_children():
            widget.destroy()
        
        # Create credential fields based on provider
        credentials = SMS_PROVIDERS.get(provider, {}).get("credentials", [])
        self.credential_vars[provider] = {}
        self.credential_entries[provider] = {}
        
        for i, cred in enumerate(credentials):
            # Label
            label_text = cred.replace("_", " ").title()
            ttk.Label(self.credentials_frame, text=f"{label_text}:", style='Accent.TLabel').grid(
                row=i//2, column=(i%2)*2, sticky=tk.W, padx=(0, 5), pady=2
            )
            
            # Entry
            var = tk.StringVar()
            self.credential_vars[provider][cred] = var
            
            # Load saved value if exists
            if provider in self.provider_credentials and cred in self.provider_credentials[provider]:
                var.set(self.provider_credentials[provider][cred])
            
            entry = ttk.Entry(self.credentials_frame, textvariable=var, width=25, style='Modern.TEntry',
                            show="*" if "key" in cred.lower() or "token" in cred.lower() or "secret" in cred.lower() else "")
            entry.grid(row=i//2, column=(i%2)*2+1, sticky=(tk.W, tk.E), padx=(0, 10), pady=2)
            self.credential_entries[provider][cred] = entry
        
        self.log_message(f"Switched to {provider} API")
    
    def test_connection(self):
        """Test API connection based on selected provider"""
        provider = self.api_provider_var.get()
        
        # Get credentials for current provider
        credentials = {}
        if provider in self.credential_vars:
            for cred_name, var in self.credential_vars[provider].items():
                credentials[cred_name] = var.get().strip()
        
        # Check if all required credentials are provided
        required_creds = SMS_PROVIDERS.get(provider, {}).get("credentials", [])
        missing_creds = [cred for cred in required_creds if not credentials.get(cred)]
        
        if missing_creds:
            messagebox.showerror("Error", f"Please provide: {', '.join(missing_creds)}")
            return
        
        # Create API instance based on provider
        try:
            if provider == "ClickSend":
                self.current_api = ClickSendSMS(credentials["username"], credentials["api_key"])
            elif provider == "Bird.com":
                self.current_api = BirdSMS(credentials["api_key"])
            elif provider == "Twilio":
                self.current_api = TwilioSMS(credentials["account_sid"], credentials["auth_token"])
            elif provider == "Octopush":
                self.current_api = OctopushSMS(credentials["user_login"], credentials["api_key"])
            elif provider == "TextMagic":
                self.current_api = TextMagicSMS(credentials["username"], credentials["api_key"])
            elif provider == "MessageBird":
                self.current_api = MessageBirdSMS(credentials["api_key"])
            elif provider == "Nexmo/Vonage":
                self.current_api = NexmoSMS(credentials["api_key"], credentials["api_secret"])
            elif provider == "Plivo":
                self.current_api = PlivoSMS(credentials["auth_id"], credentials["auth_token"])
            else:
                messagebox.showerror("Error", f"Provider {provider} not implemented yet")
                return
            
            # Test connection
            result = self.current_api.get_account_info()
            if "error" in result:
                messagebox.showerror("Connection Failed", f"Error: {result['error']}")
                self.log_message(f"{provider} connection test failed: {result['error']}")
            else:
                messagebox.showinfo("Success", f"{provider} connection successful!")
                self.log_message(f"{provider} API connection established successfully")
                
        except Exception as e:
            messagebox.showerror("Connection Failed", f"Error: {str(e)}")
            self.log_message(f"{provider} connection test failed: {str(e)}")
    
    def save_credentials(self):
        """Save credentials for all providers"""
        provider = self.api_provider_var.get()
        
        if provider not in self.provider_credentials:
            self.provider_credentials[provider] = {}
        
        # Save current provider credentials
        if provider in self.credential_vars:
            for cred_name, var in self.credential_vars[provider].items():
                self.provider_credentials[provider][cred_name] = var.get().strip()
        
        # Save to file
        try:
            with open('provider_credentials.json', 'w', encoding='utf-8') as file:
                json.dump(self.provider_credentials, file, indent=2, ensure_ascii=False)
            self.log_message(f"Credentials saved for {provider}")
            messagebox.showinfo("Success", f"Credentials saved for {provider}")
        except Exception as e:
            self.log_message(f"Error saving credentials: {str(e)}")
            messagebox.showerror("Error", f"Failed to save credentials: {str(e)}")
    
    def load_credentials(self):
        """Load credentials from file"""
        try:
            if os.path.exists('provider_credentials.json'):
                with open('provider_credentials.json', 'r', encoding='utf-8') as file:
                    self.provider_credentials = json.load(file)
                self.log_message("Credentials loaded successfully")
                
                # Update current provider fields if credentials exist
                provider = self.api_provider_var.get()
                if provider in self.provider_credentials and provider in self.credential_vars:
                    for cred_name, value in self.provider_credentials[provider].items():
                        if cred_name in self.credential_vars[provider]:
                            self.credential_vars[provider][cred_name].set(value)
        except Exception as e:
            self.log_message(f"Error loading credentials: {str(e)}")
            self.provider_credentials = {}
    
    def show_provider_comparison(self):
        """Show provider comparison window"""
        comparison_window = tk.Toplevel(self.root)
        comparison_window.title("SMS Provider Comparison")
        comparison_window.geometry("800x600")
        comparison_window.configure(bg=self.colors['bg_dark'])
        
        # Create treeview for comparison
        columns = ('Provider', 'Credentials Required', 'Description', 'Features')
        tree = ttk.Treeview(comparison_window, columns=columns, show='headings', height=20, style='Dark.Treeview')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add provider data
        for provider, info in SMS_PROVIDERS.items():
            credentials = ', '.join(info['credentials'])
            description = info['description']
            features = "Bulk SMS, Status Tracking, Account Info"
            
            tree.insert("", "end", values=(provider, credentials, description, features))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add close button
        ttk.Button(comparison_window, text="Close", command=comparison_window.destroy, style='Sky.TButton').pack(pady=10)
    
    def send_test_sms(self):
        """Send a test SMS"""
        if not self.current_api:
            messagebox.showerror("Error", "Please test connection first")
            return
        
        message = self.message_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message")
            return
        
        # Get test phone number
        test_phone = tk.simpledialog.askstring("Test SMS", "Enter test phone number (with country code):")
        if not test_phone:
            return
        
        self.log_message(f"Sending test SMS to {test_phone}")
        
        def send_thread():
            try:
                result = self.current_api.send_sms(
                    to=test_phone,
                    message=message,
                    from_name=self.from_name_var.get()
                )
                
                if "error" in result:
                    self.log_message(f"Test SMS failed: {result['error']}")
                    messagebox.showerror("Error", f"Failed to send SMS: {result['error']}")
                else:
                    self.log_message("Test SMS sent successfully")
                    messagebox.showinfo("Success", "Test SMS sent successfully!")
                    self.refresh_status()
            except Exception as e:
                self.log_message(f"Test SMS error: {str(e)}")
                messagebox.showerror("Error", f"Error sending SMS: {str(e)}")
        
        threading.Thread(target=send_thread, daemon=True).start()
    
    def send_bulk_sms(self):
        """Send bulk SMS"""
        if not self.current_api:
            messagebox.showerror("Error", "Please test connection first")
            return
        
        message = self.message_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message")
            return
        
        recipients_text = self.recipients_text.get("1.0", tk.END).strip()
        if not recipients_text:
            messagebox.showerror("Error", "Please enter recipients")
            return
        
        # Parse recipients
        recipients = []
        for line in recipients_text.split('\n'):
            line = line.strip()
            if line:
                # Try to parse as "name,phone" or just "phone"
                if ',' in line:
                    parts = line.split(',', 1)
                    recipients.append({
                        'name': parts[0].strip(),
                        'phone': parts[1].strip()
                    })
                else:
                    recipients.append({
                        'name': '',
                        'phone': line.strip()
                    })
        
        if not recipients:
            messagebox.showerror("Error", "No valid recipients found")
            return
        
        # Confirm before sending
        if not messagebox.askyesno("Confirm", f"Send SMS to {len(recipients)} recipients?"):
            return
        
        self.log_message(f"Starting bulk SMS to {len(recipients)} recipients")
        self.progress_var.set(0)
        
        def send_bulk_thread():
            try:
                result = self.current_api.send_bulk_sms(
                    recipients=recipients,
                    message=message,
                    from_name=self.from_name_var.get()
                )
                
                if "error" in result:
                    self.log_message(f"Bulk SMS failed: {result['error']}")
                    messagebox.showerror("Error", f"Failed to send bulk SMS: {result['error']}")
                else:
                    self.log_message(f"Bulk SMS sent successfully to {len(recipients)} recipients")
                    messagebox.showinfo("Success", f"Bulk SMS sent successfully to {len(recipients)} recipients!")
                    self.refresh_status()
                
                self.progress_var.set(100)
            except Exception as e:
                self.log_message(f"Bulk SMS error: {str(e)}")
                messagebox.showerror("Error", f"Error sending bulk SMS: {str(e)}")
                self.progress_var.set(0)
        
        threading.Thread(target=send_bulk_thread, daemon=True).start()
    
    def refresh_status(self):
        """Refresh SMS status and history"""
        if not self.current_api:
            return
        
        self.log_message("Refreshing SMS status...")
        
        def refresh_thread():
            try:
                result = self.current_api.get_sms_history(limit=100)
                
                if "error" in result:
                    self.log_message(f"Failed to refresh status: {result['error']}")
                    return
                
                # Clear existing history
                for item in self.history_tree.get_children():
                    self.history_tree.delete(item)
                
                # Update statistics
                total_sent = 0
                delivered = 0
                failed = 0
                
                if "data" in result and "data" in result["data"]:
                    messages = result["data"]["data"]
                    total_sent = len(messages)
                    
                    for msg in messages:
                        # Add to history tree
                        timestamp = msg.get("date", "")
                        to = msg.get("to", "")
                        body = msg.get("body", "")[:50] + "..." if len(msg.get("body", "")) > 50 else msg.get("body", "")
                        status = msg.get("status", "Unknown")
                        cost = msg.get("cost", "0")
                        
                        self.history_tree.insert("", "end", values=(
                            timestamp, to, body, status, cost
                        ))
                        
                        # Count status
                        if status.lower() in ["delivered", "sent"]:
                            delivered += 1
                        elif status.lower() in ["failed", "error"]:
                            failed += 1
                
                # Update status labels
                self.total_sent_var.set(str(total_sent))
                self.delivered_var.set(str(delivered))
                self.failed_var.set(str(failed))
                
                self.log_message(f"Status refreshed: {total_sent} total, {delivered} delivered, {failed} failed")
                
            except Exception as e:
                self.log_message(f"Error refreshing status: {str(e)}")
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def load_csv_recipients(self):
        """Load recipients from CSV file"""
        file_path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                recipients = []
                
                for row in reader:
                    if 'phone' in row or 'Phone' in row or 'mobile' in row or 'Mobile' in row:
                        phone_key = 'phone' if 'phone' in row else ('Phone' if 'Phone' in row else ('mobile' if 'mobile' in row else 'Mobile'))
                        name_key = 'name' if 'name' in row else ('Name' if 'Name' in row else '')
                        
                        phone = row[phone_key].strip()
                        name = row.get(name_key, '').strip() if name_key else ''
                        
                        if phone:
                            recipients.append(f"{name},{phone}" if name else phone)
                
                self.recipients_text.delete("1.0", tk.END)
                self.recipients_text.insert("1.0", "\n".join(recipients))
                
                self.log_message(f"Loaded {len(recipients)} recipients from CSV")
                messagebox.showinfo("Success", f"Loaded {len(recipients)} recipients from CSV file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV: {str(e)}")
            self.log_message(f"CSV load error: {str(e)}")
    
    def use_contacts(self):
        """Use saved contacts as recipients"""
        try:
            self.cursor.execute("SELECT name, phone FROM contacts")
            contacts = self.cursor.fetchall()
            
            if not contacts:
                messagebox.showinfo("Info", "No contacts saved. Please add contacts first.")
                return
            
            recipients = []
            for contact in contacts:
                name, phone = contact
                if name and phone:
                    recipients.append(f"{name},{phone}")
                elif phone:
                    recipients.append(phone)
            
            self.recipients_text.delete("1.0", tk.END)
            self.recipients_text.insert("1.0", "\n".join(recipients))
            
            self.log_message(f"Loaded {len(recipients)} recipients from contacts")
            messagebox.showinfo("Success", f"Loaded {len(recipients)} recipients from contacts")
            
        except Exception as e:
            self.log_message(f"Error loading contacts: {str(e)}")
            messagebox.showerror("Error", f"Failed to load contacts: {str(e)}")
    
    def save_contacts(self):
        """Legacy method - now handled by database"""
        pass
    
    def load_contacts(self):
        """Load contacts from database"""
        try:
            self.cursor.execute("SELECT * FROM contacts ORDER BY created_at DESC")
            self.contacts = self.cursor.fetchall()
            self.log_message(f"Loaded {len(self.contacts)} contacts from database")
        except Exception as e:
            self.log_message(f"Error loading contacts: {str(e)}")
            self.contacts = []

def main():
    """Main function to start the application"""
    try:
        root = tk.Tk()
        app = SMSToolGUI(root)
        
        # Add import for simpledialog
        import tkinter.simpledialog
        
        # Start the application
        root.mainloop()
        
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        messagebox.showerror("Error", f"Failed to start application: {str(e)}")

if __name__ == "__main__":
    main()
