import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import re
from collections import defaultdict
import threading
import json
import logging
from datetime import datetime
from pathlib import Path

class CVToolsApp:
    def __init__(self, root):
        self.root = root
        self.setup_logging()
        self.load_settings()
        self.setup_ui()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('cv_tools.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_settings(self):
        """Load user settings from JSON file"""
        self.settings_file = 'cv_tools_settings.json'
        self.default_settings = {
            'last_output_folder': os.path.expanduser('~/Downloads'),
            'default_contact_name': 'Contact',
            'auto_add_flags': False,
            'default_split_size': 100,
            'theme': 'dark'
        }
        
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    self.settings = {**self.default_settings, **json.load(f)}
            else:
                self.settings = self.default_settings
        except Exception as e:
            self.logger.error(f"Error loading settings: {e}")
            self.settings = self.default_settings
    
    def save_settings(self):
        """Save current settings to JSON file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving settings: {e}")
    
    def setup_ui(self):
        """Setup the user interface"""
        self.root.title("CV Tools Pro - Compact")
        self.root.geometry("1024x650")  # Reduced from 1200x800
        self.root.minsize(900, 600)
        
        # Apply modern theme
        self.apply_modern_theme()
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create main container with reduced padding
        main_container = ttk.Frame(self.root, padding="5")  # Reduced from 10
        main_container.pack(fill='both', expand=True)
        
        # Create notebook with tabs (removed header)
        self.create_tabs(main_container)
        
        # Setup tab contents
        self.setup_tab_contents()
        
        # Create compact status bar
        self.create_status_bar(main_container)
        
        # Load previous settings into UI
        self.load_ui_settings()
    
    def apply_modern_theme(self):
        """Apply a modern, professional theme"""
        # Color palette - Modern dark theme with blue accents
        bg_primary = '#0f0f1a'       # Deep blue-black, main background
        bg_secondary = '#1e1a32'     # Dark purple-blue, secondary background
        bg_tertiary = '#2d2547'      # Muted purple, tertiary background
        accent_blue = "#0011d2"      # Bright cyan, primary accent
        accent_light = '#6effff'     # Light cyan, light accent
        text_primary = '#ffffff'     # White, primary text
        text_secondary = '#d9d9d9'   # Light grey, secondary text
        success_green = '#2ecc71'    # Success color
        warning_orange = '#f39c12'   # Warning color
        
        self.root.configure(bg=bg_primary)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles with smaller padding
        style.configure('TNotebook', 
                       background=bg_primary, 
                       borderwidth=0,
                       tabmargins=[0, 0, 0, 0])
        
        style.configure('TNotebook.Tab', 
                       background=bg_secondary,
                       foreground=text_secondary,
                       padding=[12, 6],  # Reduced from 20, 10
                       font=('Segoe UI', 9),
                       borderwidth=0)
        
        style.map('TNotebook.Tab', 
                 background=[('selected', accent_blue),
                           ('active', bg_tertiary)],
                 foreground=[('selected', text_primary),
                           ('active', text_primary)])
        
        # Frame styles
        style.configure('TFrame', background=bg_primary)
        style.configure('Card.TFrame', background=bg_secondary, relief='flat', borderwidth=1)
        
        # Label styles
        style.configure('TLabel', 
                       background=bg_primary, 
                       foreground=text_primary, 
                       font=('Segoe UI', 8))  # Reduced font size
        
        style.configure('Heading.TLabel', 
                       background=bg_primary, 
                       foreground=text_primary, 
                       font=('Segoe UI', 12, 'bold'))  # Reduced from 16
        
        style.configure('Subheading.TLabel', 
                       background=bg_primary, 
                       foreground=accent_light, 
                       font=('Segoe UI', 10, 'bold'))
        
        # Entry styles
        style.configure('TEntry', 
                       fieldbackground=bg_secondary, 
                       foreground=text_primary,
                       borderwidth=1,
                       insertbackground=accent_blue,
                       font=('Segoe UI', 8))
        
        # Button styles - more compact
        style.configure('TButton', 
                       background=accent_blue,
                       foreground=text_primary,
                       font=('Segoe UI', 8, 'bold'),
                       borderwidth=0,
                       padding=[8, 4])  # Reduced from 15, 8
        
        style.map('TButton', 
                 background=[('active', accent_light),
                           ('pressed', '#005fa3')])
        
        style.configure('Success.TButton',
                       background=success_green)
        
        style.map('Success.TButton',
                 background=[('active', '#45a049')])
        
        # LabelFrame styles
        style.configure('TLabelframe', 
                       background=bg_primary,
                       foreground=text_primary,
                       borderwidth=1,
                       relief='solid')
        
        style.configure('TLabelframe.Label',
                       background=bg_primary,
                       foreground=accent_light,
                       font=('Segoe UI', 9, 'bold'))
        
        # Progressbar
        style.configure('TProgressbar',
                       background=accent_blue,
                       troughcolor=bg_secondary,
                       borderwidth=0,
                       lightcolor=accent_blue,
                       darkcolor=accent_blue)
        
        # Checkbutton
        style.configure('TCheckbutton',
                       background=bg_primary,
                       foreground=text_primary,
                       focuscolor='none',
                       font=('Segoe UI', 8))
        
        # Radiobutton
        style.configure('TRadiobutton',
                       background=bg_primary,
                       foreground=text_primary,
                       focuscolor='none',
                       font=('Segoe UI', 8))
        
        # Separator
        style.configure('TSeparator',
                       background=bg_tertiary)
    
    def create_status_bar(self, parent):
        """Create compact status bar at bottom"""
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill='x', side='bottom', pady=(5, 0))  # Reduced padding
        
        ttk.Separator(status_frame, orient='horizontal').pack(fill='x', pady=(0, 3))
        
        self.status_label = ttk.Label(status_frame, 
                                     text="Ready", 
                                     font=('Segoe UI', 8),
                                     foreground='#888888')
        self.status_label.pack(side='left')
        
        # Progress bar in status
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, 
                                          variable=self.progress_var, 
                                          maximum=100,
                                          length=150)  # Reduced from 200
        self.progress_bar.pack(side='right', padx=(10, 0))
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root, bg='#2d2d2d', fg='#ffffff', 
                         activebackground='#007acc', activeforeground='#ffffff')
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#ffffff')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Session", command=self.new_session)
        file_menu.add_command(label="Save Settings", command=self.save_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        tools_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#ffffff')
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Phone Validator", command=self.open_phone_validator)
        tools_menu.add_command(label="Statistics", command=self.show_statistics)
        
        help_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#ffffff')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Guide", command=self.show_help)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_tabs(self, parent):
        """Create notebook tabs"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True)
        
        self.tabs = {}
        tab_configs = [
            ('txt_to_vcf', 'TXT → VCF'),
            ('vcf_to_txt', 'VCF → TXT'),
            ('split_merge', 'Split & Merge'),
            ('categories', 'Categories'),
            ('validation', 'Validation'),
            ('statistics', 'Analytics')
        ]
        
        for tab_id, tab_name in tab_configs:
            frame = ttk.Frame(self.notebook, padding="8")  # Reduced padding
            self.tabs[tab_id] = frame
            self.notebook.add(frame, text=f" {tab_name} ")  # Reduced spacing
    
    def setup_tab_contents(self):
        """Setup content for all tabs"""
        self.setup_txt_to_vcf_tab()
        self.setup_vcf_to_txt_tab()
        self.setup_split_merge_tab()
        self.setup_categories_tab()
        self.setup_validation_tab()
        self.setup_statistics_tab()
    
    def setup_txt_to_vcf_tab(self):
        """Setup TXT to VCF conversion tab with compact layout"""
        frame = self.tabs['txt_to_vcf']
        
        # Main content area
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill='both', expand=True)
        
        # Left panel - Input
        # Mengatur left_panel untuk membagi ruang secara merata (50%)
        left_panel = ttk.LabelFrame(content_frame, text="Input", padding="8")
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 8))
        
        # File selection
        file_selection_frame = ttk.Frame(left_panel)
        file_selection_frame.pack(fill='x', pady=(0, 8))
        
        ttk.Label(file_selection_frame, text="Text Files:").pack(side='left', padx=(0, 5))
        self.txt_files_entry = ttk.Entry(file_selection_frame)
        self.txt_files_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(file_selection_frame, 
                   text="Browse", 
                   command=self.browse_txt_files,
                   width=10).pack(side='right')
        
        # Direct input
        direct_input_frame = ttk.Frame(left_panel)
        direct_input_frame.pack(fill='x', pady=(0, 3))
        ttk.Label(direct_input_frame, text="Direct Input:").pack(side='left')
        
        # Mengurangi tinggi ScrolledText
        self.number_text_area = scrolledtext.ScrolledText(
            left_panel, 
            bg='#2d2d2d', 
            fg='#ffffff', 
            insertbackground='#007acc',
            selectbackground='#007acc',
            font=('Consolas', 9),
            height=8  # Mengurangi tinggi dari 12 menjadi 8
        )
        self.number_text_area.pack(fill='both', expand=True, pady=(0, 5))
        self.number_text_area.bind('<KeyRelease>', self.update_number_count)
        
        # Processing mode di bawah text area
        processing_frame = ttk.LabelFrame(left_panel, text="Processing Mode", padding="5")
        processing_frame.pack(fill='x', pady=(0, 8))
        
        self.processing_mode = tk.StringVar(value="merge_all")
        
        merge_radio = ttk.Radiobutton(processing_frame, 
                                     text="Merge All", 
                                     variable=self.processing_mode, 
                                     value="merge_all",
                                     command=self.toggle_split_inputs)
        merge_radio.pack(anchor='w', pady=1)
        
        individual_radio = ttk.Radiobutton(processing_frame, 
                                         text="Process Individually", 
                                         variable=self.processing_mode, 
                                         value="individual",
                                         command=self.toggle_split_inputs)
        individual_radio.pack(anchor='w', pady=1)
        
        # Number count
        self.number_count_label = ttk.Label(left_panel, 
                                           text="Numbers: 0",
                                           font=('Segoe UI', 8, 'bold'),
                                           foreground='#007acc')
        self.number_count_label.pack(anchor='w')
        
        # Right panel - Configuration
        # Mengatur right_panel untuk membagi ruang secara merata (50%)
        right_panel = ttk.LabelFrame(content_frame, text="Settings", padding="8")
        right_panel.pack(side='left', fill='both', expand=True, padx=(8, 0))
        # Menggunakan expand=True, tidak perlu lagi width dan pack_propagate
        # right_panel.configure(width=280)
        # right_panel.pack_propagate(False)
        
        # Contact settings
        contact_frame = ttk.LabelFrame(right_panel, text="Contact", padding="5")
        contact_frame.pack(fill='x', pady=(0, 8))
        
        contact_name_row = ttk.Frame(contact_frame)
        contact_name_row.pack(fill='x', pady=(0, 2))
        ttk.Label(contact_name_row, text="Name:").pack(side='left')
        self.contact_name_entry = ttk.Entry(contact_name_row)
        self.contact_name_entry.pack(side='right', fill='x', expand=True, padx=(5,0))
        
        number_frame = ttk.Frame(contact_frame)
        number_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(number_frame, text="Start #:").pack(side='left')
        self.start_num_entry = ttk.Entry(number_frame, width=6)
        self.start_num_entry.pack(side='right')
        self.start_num_entry.insert(0, "1")
        
        # Split settings
        self.split_frame = ttk.LabelFrame(right_panel, text="Split", padding="5")
        self.split_frame.pack(fill='x', pady=(0, 8))
        
        self.split_size_mode = tk.StringVar(value="contacts")
        ttk.Radiobutton(self.split_frame, 
                       text="Per file", 
                       variable=self.split_size_mode, 
                       value="contacts").pack(anchor='w', pady=1)
        ttk.Radiobutton(self.split_frame, 
                       text="File count", 
                       variable=self.split_size_mode, 
                       value="files").pack(anchor='w', pady=1)
        
        split_entry_frame = ttk.Frame(self.split_frame)
        split_entry_frame.pack(fill='x', pady=(5, 0))
        
        ttk.Label(split_entry_frame, text="Value:").pack(side='left')
        self.split_size_entry = ttk.Entry(split_entry_frame, width=8)
        self.split_size_entry.pack(side='right')
        self.split_size_entry.insert(0, str(self.settings['default_split_size']))
        
        # Contact numbering mode
        numbering_frame = ttk.LabelFrame(right_panel, text="Numbering", padding="5")
        numbering_frame.pack(fill='x', pady=(0, 8))
        
        self.contact_number_mode = tk.StringVar(value="continuous")
        ttk.Radiobutton(numbering_frame, 
                       text="Reset per file", 
                       variable=self.contact_number_mode, 
                       value="per_file").pack(anchor='w', pady=1)
        ttk.Radiobutton(numbering_frame, 
                       text="Continuous", 
                       variable=self.contact_number_mode, 
                       value="continuous").pack(anchor='w', pady=1)
        
       # Output settings
        output_frame = ttk.LabelFrame(right_panel, text="Output", padding="5")
        output_frame.pack(fill='x', pady=(0, 8))

        # Mengubah tata letak label dan input menjadi atas-bawah
        ttk.Label(output_frame, text="Filename (^ for number):").pack(anchor='w', pady=(0, 2))
        self.output_vcf_entry = ttk.Entry(output_frame)
        self.output_vcf_entry.pack(fill='x', pady=(0, 5))
        self.output_vcf_entry.insert(0, "")

        ttk.Label(output_frame, text="Folder:").pack(anchor='w', pady=(0, 2))
        folder_frame = ttk.Frame(output_frame)
        folder_frame.pack(fill='x', pady=(0, 5))
        self.output_folder_entry = ttk.Entry(folder_frame)
        self.output_folder_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(folder_frame,
                   text="...",
                   command=self.browse_output_folder,
                   width=4).pack(side='right')

        # Options
        options_frame = ttk.Frame(output_frame)
        options_frame.pack(fill='x', pady=(5, 0))
        
        self.add_flags_var = tk.BooleanVar(value=self.settings['auto_add_flags'])
        ttk.Checkbutton(options_frame,
                       text="Country flags",
                       variable=self.add_flags_var).pack(anchor='w', pady=1)

        self.validate_numbers_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame,
                       text="Validate numbers",
                       variable=self.validate_numbers_var).pack(anchor='w', pady=1)
        
        # Action buttons
        action_frame = ttk.Frame(right_panel)
        action_frame.pack(fill='x', pady=(8, 0))
        
        ttk.Button(action_frame, 
                   text="Convert", 
                   command=self.convert_txt_to_vcf,
                   style='Success.TButton').pack(fill='x', pady=1)
        
        ttk.Button(action_frame, 
                   text="Preview", 
                   command=self.preview_conversion).pack(fill='x', pady=1)
        
        ttk.Button(action_frame, 
                   text="Clear", 
                   command=self.clear_inputs).pack(fill='x', pady=1)
        
        # Memanggil toggle_split_inputs untuk mengatur status awal
        self.toggle_split_inputs()

    def toggle_split_inputs(self):
        """Enable/disable split settings based on processing mode"""
        mode = self.processing_mode.get()
        state = 'normal' if mode == 'merge_all' else 'disabled'
        
        # Iterasi hanya pada widget interaktif di dalam self.split_frame
        for widget in self.split_frame.winfo_children():
            try:
                widget.configure(state=state)
            except tk.TclError:
                continue

    def setup_vcf_to_txt_tab(self):
        """Setup VCF to TXT conversion tab"""
        frame = self.tabs['vcf_to_txt']
        
        # Content
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill='both', expand=True)
        
        # Batch conversion (modified to combine all files)
        batch_frame = ttk.LabelFrame(content_frame, text="Batch to Single TXT", padding="8")
        batch_frame.pack(fill='both', expand=True)
        
        ttk.Label(batch_frame, text="VCF Files:").pack(anchor='w', pady=(0, 3))
        
        listbox_frame = ttk.Frame(batch_frame)
        listbox_frame.pack(fill='both', expand=True, pady=(0, 8))
        
        self.vcf_listbox = tk.Listbox(listbox_frame, 
                                     bg='#2d2d2d', 
                                     fg='#ffffff',
                                     selectmode=tk.EXTENDED,
                                     selectbackground='#007acc',
                                     font=('Consolas', 8))
        self.vcf_listbox.pack(fill='both', expand=True)
        
        batch_buttons = ttk.Frame(batch_frame)
        batch_buttons.pack(fill='x')
        
        ttk.Button(batch_buttons, 
                  text="Add", 
                  command=self.add_vcf_files).pack(side='left', padx=(0, 5))
        
        ttk.Button(batch_buttons, 
                  text="Remove", 
                  command=self.remove_selected_vcf).pack(side='left', padx=(0, 5))
        
        ttk.Button(batch_buttons, 
                  text="Convert All", 
                  command=self.convert_batch_vcf,
                  style='Success.TButton').pack(side='right')
    
    def setup_split_merge_tab(self):
        """Setup split and merge operations tab"""
        frame = self.tabs['split_merge']

        # Main content
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill='both', expand=True)

        # Split operations
        split_frame = ttk.LabelFrame(content_frame, text="Split Files", padding="8")
        split_frame.pack(side='left', fill='both', expand=True, padx=(0, 6))

        self.split_mode_var = tk.StringVar(value="contacts")

        # VCF Split
        vcf_split_frame = ttk.LabelFrame(split_frame, text="VCF", padding="5")
        vcf_split_frame.pack(fill='x', pady=(0, 8))
        
        vcf_file_frame = ttk.Frame(vcf_split_frame)
        vcf_file_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(vcf_file_frame, text="File:").pack(side='left')
        self.split_vcf_entry = ttk.Entry(vcf_file_frame)
        self.split_vcf_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        ttk.Button(vcf_file_frame, text="...", command=self.browse_split_vcf, width=4).pack(side='right')

        split_mode_row = ttk.Frame(vcf_split_frame)
        split_mode_row.pack(fill='x', pady=(5,0))
        ttk.Label(split_mode_row, text="Split by:").pack(side='left', padx=(0,5))
        ttk.Radiobutton(split_mode_row, text="Contacts", variable=self.split_mode_var, value="contacts").pack(side='left', padx=(0,5))
        ttk.Radiobutton(split_mode_row, text="Files", variable=self.split_mode_var, value="files").pack(side='left')

        contacts_frame = ttk.Frame(vcf_split_frame)
        contacts_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(contacts_frame, text="Value:").pack(side='left')
        self.contacts_per_file_entry = ttk.Entry(contacts_frame, width=8)
        self.contacts_per_file_entry.pack(side='right')
        self.contacts_per_file_entry.insert(0, "100")
        ttk.Button(vcf_split_frame, text="Split", command=lambda: self.split_file('vcf')).pack()

        # TXT Split
        txt_split_frame = ttk.LabelFrame(split_frame, text="TXT", padding="5")
        txt_split_frame.pack(fill='x')

        txt_file_frame = ttk.Frame(txt_split_frame)
        txt_file_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(txt_file_frame, text="File:").pack(side='left')
        self.split_txt_entry = ttk.Entry(txt_file_frame)
        self.split_txt_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        ttk.Button(txt_file_frame, text="...", command=self.browse_split_txt, width=4).pack(side='right')

        split_mode_txt_row = ttk.Frame(txt_split_frame)
        split_mode_txt_row.pack(fill='x', pady=(5,0))
        ttk.Label(split_mode_txt_row, text="Split by:").pack(side='left', padx=(0,5))
        ttk.Radiobutton(split_mode_txt_row, text="Lines", variable=self.split_mode_var, value="lines").pack(side='left', padx=(0,5))
        ttk.Radiobutton(split_mode_txt_row, text="Files", variable=self.split_mode_var, value="files").pack(side='left')

        lines_frame = ttk.Frame(txt_split_frame)
        lines_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(lines_frame, text="Value:").pack(side='left')
        self.lines_per_file_entry = ttk.Entry(lines_frame, width=8)
        self.lines_per_file_entry.pack(side='right')
        self.lines_per_file_entry.insert(0, "1000")
        ttk.Button(txt_split_frame, text="Split", command=lambda: self.split_file('txt')).pack()

        # Add New Section for 'Add Numbers'
        add_numbers_frame = ttk.LabelFrame(content_frame, text="Add Numbers to VCF", padding="8")
        add_numbers_frame.pack(side='left', fill='both', expand=True, padx=(6, 6))

        ttk.Label(add_numbers_frame, text="Select VCF Files:").pack(anchor='w', pady=(0, 2))
        self.add_vcf_listbox = tk.Listbox(
            add_numbers_frame,
            bg='#2d2d2d',
            fg='#ffffff',
            selectbackground='#007acc',
            font=('Consolas', 8),
            height=3,
            selectmode=tk.EXTENDED
        )
        self.add_vcf_listbox.pack(fill='x', pady=(0, 3))
        vcf_add_btn_frame = ttk.Frame(add_numbers_frame)
        vcf_add_btn_frame.pack(fill='x', pady=(0, 5))
        ttk.Button(vcf_add_btn_frame, text="Add Files", command=self.browse_add_vcf_file, width=10).pack(side='left', padx=(0, 5))
        ttk.Button(vcf_add_btn_frame, text="Remove", command=self.remove_add_vcf_file, width=10).pack(side='left')

        ttk.Label(add_numbers_frame, text="Enter Numbers:").pack(anchor='w', pady=(0, 2))
        self.add_numbers_text = scrolledtext.ScrolledText(add_numbers_frame, height=3, bg='#2d2d2d', fg='#ffffff', font=('Consolas', 8), insertbackground='#007acc')
        self.add_numbers_text.pack(fill='both', expand=True, pady=(0, 8))

        ttk.Label(add_numbers_frame, text="Contact Naming:").pack(anchor='w', pady=(0, 2))
        self.add_naming_mode = tk.StringVar(value="pattern")
        ttk.Radiobutton(add_numbers_frame, text="Follow existing pattern", variable=self.add_naming_mode, value="pattern").pack(anchor='w', pady=1)
        ttk.Radiobutton(add_numbers_frame, text="Custom name", variable=self.add_naming_mode, value="custom").pack(anchor='w', pady=1)
        self.add_custom_name_entry = ttk.Entry(add_numbers_frame)
        self.add_custom_name_entry.pack(fill='x', pady=(5, 5))

        self.add_flags_var_merge = tk.BooleanVar(value=False)
        ttk.Checkbutton(add_numbers_frame,
                       text="Add country flags",
                       variable=self.add_flags_var_merge).pack(anchor='w', pady=(5, 5))

        ttk.Button(add_numbers_frame, text="Add Numbers", command=self.add_numbers_to_vcf, style='Success.TButton').pack(fill='x')


        # Merge operations
        merge_frame = ttk.LabelFrame(content_frame, text="Merge Files", padding="8")
        merge_frame.pack(side='right', fill='both', expand=True, padx=(6, 0))
        
        ttk.Label(merge_frame, text="Files:").pack(anchor='w', pady=(0, 3))
        self.merge_listbox = tk.Listbox(merge_frame,
                                       bg='#2d2d2d',
                                       fg='#ffffff',
                                       selectbackground='#007acc',
                                       font=('Consolas', 8))
        self.merge_listbox.pack(fill='both', expand=True, pady=(0, 8))
        merge_buttons_frame = ttk.Frame(merge_frame)
        merge_buttons_frame.pack(fill='x', pady=(0, 8))
        ttk.Button(merge_buttons_frame,
                  text="Add VCF",
                  command=self.add_merge_vcf_files).pack(side='left', padx=(0, 3))
        ttk.Button(merge_buttons_frame,
                  text="Add TXT",
                  command=self.add_merge_txt_files).pack(side='left', padx=(0, 3))
        ttk.Button(merge_buttons_frame,
                  text="Remove",
                  command=self.remove_merge_files).pack(side='right')
                  
        merge_output_frame = ttk.Frame(merge_frame)
        merge_output_frame.pack(fill='x', pady=(0, 5))
        ttk.Label(merge_output_frame, text="Output:").pack(side='left')
        self.merge_output_entry = ttk.Entry(merge_output_frame)
        self.merge_output_entry.pack(side='right', fill='x', expand=True, padx=(5,0))
        self.merge_output_entry.insert(0, "merged_contacts.vcf")

        self.remove_duplicates_var = tk.BooleanVar()
        ttk.Checkbutton(merge_frame,
                       text="Remove duplicates",
                       variable=self.remove_duplicates_var).pack(anchor='w', pady=(0, 8))
        ttk.Button(merge_frame,
                  text="Merge",
                  command=self.merge_files,
                  style='Success.TButton').pack()
    
    def setup_categories_tab(self):
        """Setup categories tab"""
        frame = self.tabs['categories']
        
        # Categories frame
        categories_frame = ttk.Frame(frame)
        categories_frame.pack(fill='both', expand=True, pady=(0, 8))
        
        # Admin category
        admin_frame = ttk.LabelFrame(categories_frame, text="ADMIN", padding="5")
        admin_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        ttk.Label(admin_frame, text="Name:").pack(anchor='w', pady=(0, 2))
        self.admin_name_entry = ttk.Entry(admin_frame)
        self.admin_name_entry.pack(fill='x', pady=(0, 5))
        self.admin_name_entry.insert(0, "ADMIN")
        
        ttk.Label(admin_frame, text="Numbers:").pack(anchor='w', pady=(0, 2))
        self.admin_text = scrolledtext.ScrolledText(
            admin_frame, 
            height=8,  # Reduced
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.admin_text.pack(fill='both', expand=True)
        
        # Navy category
        navy_frame = ttk.LabelFrame(categories_frame, text="NAVY", padding="5")
        navy_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        ttk.Label(navy_frame, text="Name:").pack(anchor='w', pady=(0, 2))
        self.navy_name_entry = ttk.Entry(navy_frame)
        self.navy_name_entry.pack(fill='x', pady=(0, 5))
        self.navy_name_entry.insert(0, "NAVY")
        
        ttk.Label(navy_frame, text="Numbers:").pack(anchor='w', pady=(0, 2))
        self.navy_text = scrolledtext.ScrolledText(
            navy_frame, 
            height=8,
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.navy_text.pack(fill='both', expand=True)
        
        # Member category
        member_frame = ttk.LabelFrame(categories_frame, text="MEMBER", padding="5")
        member_frame.pack(side='left', fill='both', expand=True)
        
        ttk.Label(member_frame, text="Name:").pack(anchor='w', pady=(0, 2))
        self.member_name_entry = ttk.Entry(member_frame)
        self.member_name_entry.pack(fill='x', pady=(0, 5))
        self.member_name_entry.insert(0, "MEMBER")
        
        ttk.Label(member_frame, text="Numbers:").pack(anchor='w', pady=(0, 2))
        self.member_text = scrolledtext.ScrolledText(
            member_frame, 
            height=8,
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.member_text.pack(fill='both', expand=True)
        
        # Output settings - compact single row
        output_frame = ttk.LabelFrame(frame, text="Output", padding="8")
        output_frame.pack(fill='x')
        
        output_row = ttk.Frame(output_frame)
        output_row.pack(fill='x', pady=(0, 5))
        
        ttk.Label(output_row, text="Filename:").pack(side='left')
        self.category_output_entry = ttk.Entry(output_row, width=15)
        self.category_output_entry.pack(side='left', padx=(5, 10))
        
        ttk.Label(output_row, text="Folder:").pack(side='left')
        self.category_folder_entry = ttk.Entry(output_row)
        self.category_folder_entry.pack(side='left', fill='x', expand=True, padx=(5, 5))
        
        ttk.Button(output_row, 
                  text="...", 
                  command=self.browse_category_folder,
                  width=4).pack(side='right')
        
        # Options and actions - single row
        options_frame = ttk.Frame(output_frame)
        options_frame.pack(fill='x')
        
        self.category_flags_var = tk.BooleanVar()
        ttk.Checkbutton(options_frame, 
                       text="Country flags", 
                       variable=self.category_flags_var).pack(side='left')
        
        # Action buttons
        action_frame = ttk.Frame(options_frame)
        action_frame.pack(side='right')
        
        ttk.Button(action_frame, 
                  text="Convert", 
                  command=self.convert_categories,
                  style='Success.TButton').pack(side='left', padx=(0, 5))
        
        ttk.Button(action_frame, 
                  text="Clear", 
                  command=self.clear_categories).pack(side='left')

    
    def setup_validation_tab(self):
        """Setup phone number validation tab"""
        frame = self.tabs['validation']
        
        # Input section
        input_frame = ttk.LabelFrame(frame, text="Input Files", padding="8")
        input_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(input_frame, text="Files to Validate:").pack(anchor='w', pady=(0, 3))
        
        listbox_frame = ttk.Frame(input_frame)
        listbox_frame.pack(fill='x', pady=(0, 8))
        
        self.validation_listbox = tk.Listbox(
            listbox_frame, 
            height=4,  # Reduced
            bg='#2d2d2d', 
            fg='#ffffff',
            selectbackground='#007acc',
            font=('Consolas', 8)
        )
        self.validation_listbox.pack(fill='x')
        
        validation_buttons = ttk.Frame(input_frame)
        validation_buttons.pack(fill='x')
        
        ttk.Button(validation_buttons, 
                  text="Add", 
                  command=self.add_validation_files).pack(side='left', padx=(0, 5))
        
        ttk.Button(validation_buttons, 
                  text="Clear", 
                  command=self.clear_validation_files).pack(side='left', padx=(0, 5))
        
        ttk.Button(validation_buttons, 
                  text="Validate", 
                  command=self.validate_and_check_duplicates,
                  style='Success.TButton').pack(side='right')
        
        # Results section
        results_frame = ttk.LabelFrame(frame, text="Results", padding="8")
        results_frame.pack(fill='both', expand=True)
        
        self.validation_results = scrolledtext.ScrolledText(
            results_frame, 
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.validation_results.pack(fill='both', expand=True, pady=(0, 8))
        
        ttk.Button(results_frame, 
                  text="Export", 
                  command=self.export_validation_results).pack()
    
    def setup_statistics_tab(self):
        """Setup statistics and analytics tab"""
        frame = self.tabs['statistics']
        
        # Analysis input
        analysis_frame = ttk.LabelFrame(frame, text="File Analysis", padding="8")
        analysis_frame.pack(fill='x', pady=(0, 10))
        
        file_frame = ttk.Frame(analysis_frame)
        file_frame.pack(fill='x', pady=(0, 8))
        
        ttk.Label(file_frame, text="File:").pack(anchor='w', pady=(0, 3))
        
        file_entry_frame = ttk.Frame(file_frame)
        file_entry_frame.pack(fill='x')
        
        self.stats_file_entry = ttk.Entry(file_entry_frame)
        self.stats_file_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(file_entry_frame, 
                  text="Browse", 
                  command=self.browse_stats_file,
                  width=10).pack(side='left', padx=(0, 5))
        
        ttk.Button(file_entry_frame, 
                  text="Analyze", 
                  command=self.analyze_file,
                  style='Success.TButton',
                  width=10).pack(side='right')
        
        # Results display
        results_frame = ttk.Frame(frame)
        results_frame.pack(fill='both', expand=True)
        
        # Basic statistics
        basic_frame = ttk.LabelFrame(results_frame, text="Statistics", padding="8")
        basic_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        self.stats_text = scrolledtext.ScrolledText(
            basic_frame, 
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.stats_text.pack(fill='both', expand=True)
        
        # Country distribution
        country_frame = ttk.LabelFrame(results_frame, text="Countries", padding="8")
        country_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        self.country_text = scrolledtext.ScrolledText(
            country_frame, 
            bg='#2d2d2d', 
            fg='#ffffff',
            font=('Consolas', 8),
            insertbackground='#007acc'
        )
        self.country_text.pack(fill='both', expand=True)

    # Country flags mapping
    COUNTRY_FLAGS = {
        '1': '🇺🇸',    # USA/Canada
        '7': '🇷🇺',    # Russia
        '20': '🇪🇬',   # Egypt
        '27': '🇿🇦',   # South Africa
        '30': '🇬🇷',   # Greece
        '31': '🇳🇱',   # Netherlands
        '32': '🇧🇪',   # Belgium
        '33': '🇫🇷',   # France
        '34': '🇪🇸',   # Spain
        '36': '🇭🇺',   # Hungary
        '39': '🇮🇹',   # Italy
        '40': '🇷🇴',   # Romania
        '41': '🇨🇭',   # Switzerland
        '43': '🇦🇹',   # Austria
        '44': '🇬🇧',   # UK
        '45': '🇩🇰',   # Denmark
        '46': '🇸🇪',   # Sweden
        '47': '🇳🇴',   # Norway
        '48': '🇵🇱',   # Poland
        '49': '🇩🇪',   # Germany
        '51': '🇵🇪',   # Peru
        '52': '🇲🇽',   # Mexico
        '53': '🇨🇺',   # Cuba
        '54': '🇦🇷',   # Argentina
        '55': '🇧🇷',   # Brazil
        '56': '🇨🇱',   # Chile
        '57': '🇨🇴',   # Colombia
        '58': '🇻🇪',   # Venezuela
        '60': '🇲🇾',   # Malaysia
        '61': '🇦🇺',   # Australia
        '62': '🇮🇩',   # Indonesia
        '63': '🇵🇭',   # Philippines
        '64': '🇳🇿',   # New Zealand
        '65': '🇸🇬',   # Singapore
        '66': '🇹🇭',   # Thailand
        '81': '🇯🇵',   # Japan
        '82': '🇰🇷',   # South Korea
        '84': '🇻🇳',   # Vietnam
        '86': '🇨🇳',   # China
        '90': '🇹🇷',   # Turkey
        '91': '🇮🇳',   # India
        '92': '🇵🇰',   # Pakistan
        '93': '🇦🇫',   # Afghanistan
        '94': '🇱🇰',   # Sri Lanka
        '95': '🇲🇲',   # Myanmar
        '98': '🇮🇷',   # Iran
        '212': '🇲🇦',  # Morocco
        '213': '🇩🇿',  # Algeria
        '216': '🇹🇳',  # Tunisia
        '218': '🇱🇾',  # Libya
        '220': '🇬🇲',  # Gambia
        '221': '🇸🇳',  # Senegal
        '222': '🇲🇷',  # Mauritania
        '223': '🇲🇱',  # Mali
        '224': '🇬🇳',  # Guinea
        '225': '🇨🇮',  # Ivory Coast
        '226': '🇧🇫',  # Burkina Faso
        '227': '🇳🇪',  # Niger
        '228': '🇹🇬',  # Togo
        '229': '🇧🇯',  # Benin
        '230': '🇲🇺',  # Mauritius
        '231': '🇱🇷',  # Liberia
        '232': '🇸🇱',  # Sierra Leone
        '233': '🇬🇭',  # Ghana
        '234': '🇳🇬',  # Nigeria
        '235': '🇹🇩',  # Chad
        '236': '🇨🇫',  # Central African Republic
        '237': '🇨🇲',  # Cameroon
        '238': '🇨🇻',  # Cape Verde
        '239': '🇸🇹',  # São Tomé and Príncipe
        '240': '🇬🇶',  # Equatorial Guinea
        '241': '🇬🇦',  # Gabon
        '242': '🇨🇬',  # Republic of the Congo
        '243': '🇨🇩',  # Democratic Republic of the Congo
        '244': '🇦🇴',  # Angola
        '245': '🇬🇼',  # Guinea-Bissau
        '246': '🇮🇴',  # British Indian Ocean Territory
        '247': '🇦🇨',  # Ascension Island
        '248': '🇸🇨',  # Seychelles
        '249': '🇸🇩',  # Sudan
        '250': '🇷🇼',  # Rwanda
        '251': '🇪🇹',  # Ethiopia
        '252': '🇸🇴',  # Somalia
        '253': '🇩🇯',  # Djibouti
        '254': '🇰🇪',  # Kenya
        '255': '🇹🇿',  # Tanzania
        '256': '🇺🇬',  # Uganda
        '257': '🇧🇮',  # Burundi
        '258': '🇲🇿',  # Mozambique
        '260': '🇿🇲',  # Zambia
        '261': '🇲🇬',  # Madagascar
        '262': '🇷🇪',  # Réunion
        '263': '🇿🇼',  # Zimbabwe
        '264': '🇳🇦',  # Namibia
        '265': '🇲🇼',  # Malawi
        '266': '🇱🇸',  # Lesotho
        '267': '🇧🇼',  # Botswana
        '268': '🇸🇿',  # Eswatini
        '269': '🇰🇲',  # Comoros
        '290': '🇸🇭',  # Saint Helena
        '291': '🇪🇷',  # Eritrea
        '297': '🇦🇼',  # Aruba
        '298': '🇫🇴',  # Faroe Islands
        '299': '🇬🇱',  # Greenland
        '350': '🇬🇮',  # Gibraltar
        '351': '🇵🇹',  # Portugal
        '352': '🇱🇺',  # Luxembourg
        '353': '🇮🇪',  # Ireland
        '354': '🇮🇸',  # Iceland
        '355': '🇦🇱',  # Albania
        '356': '🇲🇹',  # Malta
        '357': '🇨🇾',  # Cyprus
        '358': '🇫🇮',  # Finland
        '359': '🇧🇬',  # Bulgaria
        '370': '🇱🇹',  # Lithuania
        '371': '🇱🇻',  # Latvia
        '372': '🇪🇪',  # Estonia
        '373': '🇲🇩',  # Moldova
        '374': '🇦🇲',  # Armenia
        '375': '🇧🇾',  # Belarus
        '376': '🇦🇩',  # Andorra
        '377': '🇲🇨',  # Monaco
        '378': '🇸🇲',  # San Marino
        '380': '🇺🇦',  # Ukraine
        '381': '🇷🇸',  # Serbia
        '382': '🇲🇪',  # Montenegro
        '383': '🇽🇰',  # Kosovo
        '385': '🇭🇷',  # Croatia
        '386': '🇸🇮',  # Slovenia
        '387': '🇧🇦',  # Bosnia and Herzegovina
        '389': '🇲🇰',  # North Macedonia
        '420': '🇨🇿',  # Czech Republic
        '421': '🇸🇰',  # Slovakia
        '423': '🇱🇮',  # Liechtenstein
        '500': '🇫🇰',  # Falkland Islands
        '501': '🇧🇿',  # Belize
        '502': '🇬🇹',  # Guatemala
        '503': '🇸🇻',  # El Salvador
        '504': '🇭🇳',  # Honduras
        '505': '🇳🇮',  # Nicaragua
        '506': '🇨🇷',  # Costa Rica
        '507': '🇵🇦',  # Panama
        '508': '🇵🇲',  # Saint Pierre and Miquelon
        '509': '🇭🇹',  # Haiti
        '590': '🇬🇵',  # Guadeloupe
        '591': '🇧🇴',  # Bolivia
        '592': '🇬🇾',  # Guyana
        '593': '🇪🇨',  # Ecuador
        '594': '🇬🇫',  # French Guiana
        '595': '🇵🇾',  # Paraguay
        '596': '🇲🇶',  # Martinique
        '597': '🇸🇷',  # Suriname
        '598': '🇺🇾',  # Uruguay
        '599': '🇨🇼',  # Curaçao
        '670': '🇹🇱',  # East Timor
        '672': '🇳🇫',  # Norfolk Island
        '673': '🇧🇳',  # Brunei
        '674': '🇳🇷',  # Nauru
        '675': '🇵🇬',  # Papua New Guinea
        '676': '🇹🇴',  # Tonga
        '677': '🇸🇧',  # Solomon Islands
        '678': '🇻🇺',  # Vanuatu
        '679': '🇫🇯',  # Fiji
        '680': '🇵🇼',  # Palau
        '681': '🇼🇫',  # Wallis and Futuna
        '682': '🇨🇰',  # Cook Islands
        '683': '🇳🇺',  # Niue
        '684': '🇦🇸',  # American Samoa
        '685': '🇼🇸',  # Samoa
        '686': '🇰🇮',  # Kiribati
        '687': '🇳🇨',  # New Caledonia
        '688': '🇹🇻',  # Tuvalu
        '689': '🇵🇫',  # French Polynesia
        '690': '🇹🇰',  # Tokelau
        '691': '🇫🇲',  # Micronesia
        '692': '🇲🇭',  # Marshall Islands
        '850': '🇰🇵',  # North Korea
        '852': '🇭🇰',  # Hong Kong
        '853': '🇲🇴',  # Macau
        '855': '🇰🇭',  # Cambodia
        '856': '🇱🇦',  # Laos
        '880': '🇧🇩',  # Bangladesh
        '886': '🇹🇼',  # Taiwan
        '960': '🇲🇻',  # Maldives
        '961': '🇱🇧',  # Lebanon
        '962': '🇯🇴',  # Jordan
        '963': '🇸🇾',  # Syria
        '964': '🇮🇶',  # Iraq
        '965': '🇰🇼',  # Kuwait
        '966': '🇸🇦',  # Saudi Arabia
        '967': '🇾🇪',  # Yemen
        '968': '🇴🇲',  # Oman
        '970': '🇵🇸',  # Palestine
        '971': '🇦🇪',  # UAE
        '972': '🇮🇱',  # Israel
        '973': '🇧🇭',  # Bahrain
        '974': '🇶🇦',  # Qatar
        '975': '🇧🇹',  # Bhutan
        '976': '🇲🇳',  # Mongolia
        '977': '🇳🇵',  # Nepal
        '992': '🇹🇯',  # Tajikistan
        '993': '🇹🇲',  # Turkmenistan
        '994': '🇦🇿',  # Azerbaijan
        '995': '🇬🇪',  # Georgia
        '996': '🇰🇬',  # Kyrgyzstan
        '998': '🇺🇿',  # Uzbekistan
    }

    def get_country_flag(self, phone_number):
        """Get country flag emoji based on phone number"""
        clean_number = re.sub(r'[^\d]', '', str(phone_number))
        
        # Check for country codes of different lengths
        for length in [4, 3, 2, 1]:
            if len(clean_number) >= length:
                country_code = clean_number[:length]
                if country_code in self.COUNTRY_FLAGS:
                    return self.COUNTRY_FLAGS[country_code]
        return '🌐'  # Default global icon

    def validate_phone_number(self, number):
        """Basic validation for phone number format"""
        clean_number = re.sub(r'[^\d+]', '', str(number))
        
        # Remove leading + if present
        if clean_number.startswith('+'):
            clean_number = clean_number[1:]
        
        # Check basic format
        if len(clean_number) < 7 or len(clean_number) > 15:
            return False, "Invalid length (should be 7-15 digits)"
        
        if not clean_number.isdigit():
            return False, "Contains invalid characters"
            
        return True, "Valid"
    
    def extract_numbers_from_text(self, text):
        """Extract and clean phone numbers from text, with a normalization for Indonesian numbers."""
        lines = text.strip().split('\n')
        numbers = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Find potential phone numbers in the line
            potential_numbers = re.findall(r'[\+]?[\d\-\(\)\s]+', line)

            for num in potential_numbers:
                # Clean the number
                clean_num = re.sub(r'[^\d]', '', num)

                # Normalization for Indonesian numbers starting with '08'
                if clean_num.startswith('08') and len(clean_num) >= 10:
                    clean_num = '628' + clean_num[2:]

                # Validate minimum length and append
                if len(clean_num) >= 7:
                    numbers.append(clean_num)

        return numbers

    def extract_phone_numbers_from_vcf(self, file_path):
        """Extract phone numbers from VCF file"""
        numbers = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                # Find all TEL entries
                tel_entries = re.findall(r'TEL[^:]*:([^\n\r]+)', content, re.IGNORECASE)
                
                for tel in tel_entries:
                    # Clean the number
                    clean_number = re.sub(r'[^\d]', '', tel.strip())
                    if len(clean_number) >= 7:
                        numbers.append(clean_number)
                        
        except Exception as e:
            self.logger.error(f"Error reading VCF file {file_path}: {e}")
            
        return numbers
    
    def update_number_count(self, event=None):
        """Update the number count display"""
        total_numbers = 0
        
        # Count numbers from direct input
        text = self.number_text_area.get("1.0", tk.END).strip()
        if text:
            total_numbers += len(self.extract_numbers_from_text(text))
        
        # Count numbers from selected files
        files_text = self.txt_files_entry.get().strip()
        if files_text:
            files = [f.strip() for f in files_text.split(",") if f.strip()]
            for file_path in files:
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            total_numbers += len(self.extract_numbers_from_text(content))
                    except Exception as e:
                        self.logger.error(f"Error reading file {file_path}: {e}")
        
        self.number_count_label.config(text=f"Numbers: {total_numbers}")
    
    def toggle_split_inputs(self):
        """Enable/disable split settings based on processing mode"""
        mode = self.processing_mode.get()
        state = 'normal' if mode == 'merge_all' else 'disabled'
        
        # Iterasi hanya pada widget interaktif di dalam self.split_frame
        for widget in self.split_frame.winfo_children():
            # Periksa apakah widget mendukung opsi 'state'
            try:
                widget.configure(state=state)
            except tk.TclError:
                # Abaikan widget yang tidak mendukung opsi state
                continue
        
        # Output vcf entry sekarang selalu aktif, jadi tidak perlu diubah di sini.
        # Logika untuk mengaktifkan/menonaktifkan input ini sudah dipisahkan dari fungsi ini.
    # File browser methods
    def browse_txt_files(self):
        """Browse for text files"""
        files = filedialog.askopenfilenames(
            title="Select Text Files",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if files:
            self.txt_files_entry.delete(0, tk.END)
            self.txt_files_entry.insert(0, ", ".join(files))
            self.update_number_count()
    
    def browse_output_folder(self):
        """Browse for output folder"""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder_entry.delete(0, tk.END)
            self.output_folder_entry.insert(0, folder)
            self.settings['last_output_folder'] = folder
            self.save_settings()
    
    def browse_vcf_file(self):
        """Browse for single VCF file"""
        file_path = filedialog.askopenfilename(
            title="Select VCF File",
            filetypes=[("VCF files", "*.vcf"), ("All files", "*.*")]
        )
        if file_path:
            self.vcf_file_entry.delete(0, tk.END)
            self.vcf_file_entry.insert(0, file_path)
    
    def browse_split_vcf(self):
        """Browse for VCF file to split"""
        file_path = filedialog.askopenfilename(
            title="Select VCF File to Split",
            filetypes=[("VCF files", "*.vcf")]
        )
        if file_path:
            self.split_vcf_entry.delete(0, tk.END)
            self.split_vcf_entry.insert(0, file_path)
    
    def browse_split_txt(self):
        """Browse for TXT file to split"""
        file_path = filedialog.askopenfilename(
            title="Select TXT File to Split",
            filetypes=[("Text files", "*.txt")]
        )
        if file_path:
            self.split_txt_entry.delete(0, tk.END)
            self.split_txt_entry.insert(0, file_path)
    
    def browse_category_folder(self):
        """Browse for category output folder"""
        folder = filedialog.askdirectory(title="Select Category Output Folder")
        if folder:
            self.category_folder_entry.delete(0, tk.END)
            self.category_folder_entry.insert(0, folder)
    
    def browse_stats_file(self):
        """Browse for file to analyze"""
        file_path = filedialog.askopenfilename(
            title="Select File to Analyze",
            filetypes=[
                ("All supported", "*.vcf;*.txt"),
                ("VCF files", "*.vcf"), 
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.stats_file_entry.delete(0, tk.END)
            self.stats_file_entry.insert(0, file_path)

    # Conversion methods
    def preview_conversion(self):
        """Preview the conversion before processing"""
        try:
            # Get all numbers
            all_numbers = self._gather_all_numbers()
            
            if not all_numbers:
                messagebox.showwarning("Warning", "No phone numbers found to convert.")
                return
            
            # Remove duplicates while preserving order
            unique_numbers = []
            seen = set()
            for num in all_numbers:
                if num not in seen:
                    if self.validate_numbers_var.get():
                        is_valid, _ = self.validate_phone_number(num)
                        if is_valid:
                            unique_numbers.append(num)
                            seen.add(num)
                    else:
                        unique_numbers.append(num)
                        seen.add(num)
            
            self._show_preview_window(unique_numbers)
            
        except Exception as e:
            self.logger.error(f"Error in preview: {e}")
            messagebox.showerror("Error", f"Preview failed: {str(e)}")
    
    def _gather_all_numbers(self):
        """Gather all numbers from files and direct input"""
        all_numbers = []
        
        # Get numbers from files
        files_text = self.txt_files_entry.get().strip()
        if files_text:
            files = [f.strip() for f in files_text.split(",") if f.strip()]
            for file_path in files:
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            numbers = self.extract_numbers_from_text(content)
                            all_numbers.extend(numbers)
                    except Exception as e:
                        self.logger.error(f"Error reading file {file_path}: {e}")
        
        # Get numbers from direct input
        direct_input = self.number_text_area.get("1.0", tk.END).strip()
        if direct_input:
            numbers = self.extract_numbers_from_text(direct_input)
            all_numbers.extend(numbers)
        
        return all_numbers
    
    def _show_preview_window(self, numbers):
        """Show preview window with sample contacts"""
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Preview")
        preview_window.geometry("500x400")  # Smaller
        preview_window.configure(bg='#1a1a1a')
        preview_window.transient(self.root)
        preview_window.grab_set()
        
        # Header
        header_frame = ttk.Frame(preview_window, padding="10")
        header_frame.pack(fill='x')
        
        ttk.Label(header_frame, 
                 text=f"Preview: {len(numbers)} unique numbers found", 
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        
        # Preview content
        preview_frame = ttk.Frame(preview_window, padding="10")
        preview_frame.pack(fill='both', expand=True)
        
        preview_text = scrolledtext.ScrolledText(
            preview_frame, 
            bg='#2d2d2d', 
            fg='#ffffff',
            insertbackground='#007acc',
            font=('Consolas', 8)
        )
        preview_text.pack(fill='both', expand=True, pady=(0, 10))
        
        # Generate preview content
        contact_name = self.contact_name_entry.get() or "Contact"
        add_flags = self.add_flags_var.get()
        
        preview_content = "Sample VCF entries that will be created:\n\n"
        
        # Show first 15 contacts as preview
        sample_size = min(15, len(numbers))
        for i, number in enumerate(numbers[:sample_size], 1):
            flag = self.get_country_flag(number) if add_flags else ""
            name = f"{flag} {contact_name}_{i:03d}" if flag else f"{contact_name}_{i:03d}"
            preview_content += f"Contact {i}: {name} → +{number}\n"
        
        if len(numbers) > sample_size:
            preview_content += f"\n... and {len(numbers) - sample_size} more contacts"
        
        preview_text.insert("1.0", preview_content)
        preview_text.config(state='disabled')
        
        # Buttons
        button_frame = ttk.Frame(preview_window, padding="10")
        button_frame.pack(fill='x')
        
        ttk.Button(button_frame, 
                  text="Convert", 
                  command=lambda: [preview_window.destroy(), self.convert_txt_to_vcf()],
                  style='Success.TButton').pack(side='left', padx=(0, 5))
        
        ttk.Button(button_frame, 
                  text="Cancel", 
                  command=preview_window.destroy).pack(side='left')
    
    def convert_txt_to_vcf(self):
        """Convert TXT to VCF format"""
        try:
            # Validate output folder
            output_folder = self.output_folder_entry.get()
            if not output_folder:
                messagebox.showerror("Error", "Please select an output folder.")
                return
            
            threading.Thread(target=self._perform_txt_to_vcf_conversion, daemon=True).start()
            
        except Exception as e:
            self.logger.error(f"Error starting conversion: {e}")
            messagebox.showerror("Error", f"Conversion failed to start: {str(e)}")
    
    def _perform_txt_to_vcf_conversion(self):
        """Perform the actual TXT to VCF conversion"""
        self.status_label.config(text="Converting...")
        self.progress_var.set(0)

        output_folder = self.output_folder_entry.get()

        try:
            if self.processing_mode.get() == "merge_all":
                all_numbers = self._gather_all_numbers()
                if not all_numbers:
                    messagebox.showwarning("Warning", "No phone numbers found to convert.")
                    return

                unique_numbers = self._filter_numbers(all_numbers)

                self.progress_var.set(50)

                base_output_name = self.output_vcf_entry.get().strip()

                pattern = re.search(r'(\D+)(\d+)-(\d+)', base_output_name)

                calculated_split_size = 0
                is_calculated_split = False
                extracted_prefix = ""
                extracted_start_num = 0

                if pattern:
                    extracted_prefix = pattern.group(1).strip()
                    extracted_start_num = int(pattern.group(2))
                    end_num = int(pattern.group(3))

                    if extracted_start_num >= end_num:
                        messagebox.showerror("Error", "Start number must be less than end number.")
                        return

                    calculated_split_size = end_num - extracted_start_num + 1
                    is_calculated_split = True
                    self.logger.info(f"Detected filename pattern, calculated {calculated_split_size} files.")

                try:
                    split_value = int(self.split_size_entry.get())
                except (ValueError, tk.TclError):
                    split_value = 0

                if is_calculated_split:
                    self.split_size_mode.set("files")
                    self.split_size_entry.delete(0, tk.END)
                    self.split_size_entry.insert(0, str(calculated_split_size))
                    self._generate_vcf_files(unique_numbers, output_folder, prefix=extracted_prefix, start_num=extracted_start_num)
                elif split_value > 0:
                    self._generate_vcf_files(unique_numbers, output_folder)
                else:
                    filename_stem = base_output_name or "all_contacts"
                    self._generate_single_vcf_file(unique_numbers, output_folder, filename_stem)
            
            else: # Process Individually
                files_text = self.txt_files_entry.get().strip()
                files = [f.strip() for f in files_text.split(",") if f.strip()]
                
                # Cek jika tidak ada file, proses input langsung
                if not files:
                    direct_input = self.number_text_area.get("1.0", tk.END).strip()
                    if not direct_input:
                        messagebox.showwarning("Warning", "No files or direct input found to process.")
                        return
                    
                    numbers = self.extract_numbers_from_text(direct_input)
                    unique_numbers = self._filter_numbers(numbers)
                    
                    base_output_name = self.output_vcf_entry.get().strip() or "direct_input_contacts"
                    self._generate_single_vcf_file(unique_numbers, output_folder, base_output_name)
                    
                else:
                    base_output_name = self.output_vcf_entry.get().strip()
                    
                    # Logika baru untuk 1 file
                    if len(files) == 1:
                        file_path = files[0]
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            numbers = self.extract_numbers_from_text(f.read())
                        unique_numbers = self._filter_numbers(numbers)
                        
                        if base_output_name:
                            filename_stem = base_output_name.replace('^', Path(file_path).stem) if '^' in base_output_name else base_output_name
                        else:
                            filename_stem = Path(file_path).stem
                        
                        self._generate_single_vcf_file(unique_numbers, output_folder, filename_stem)
                        self.progress_var.set(100)
                    else:
                        try:
                            start_num = int(self.start_num_entry.get())
                        except ValueError:
                            start_num = 1
                        
                        for i, file_path in enumerate(files):
                            if os.path.exists(file_path):
                                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                    numbers = self.extract_numbers_from_text(f.read())
                                
                                unique_numbers = self._filter_numbers(numbers)
                                
                                if base_output_name:
                                    filename_stem = base_output_name.replace('^', str(start_num + i)) if '^' in base_output_name else f"{base_output_name}_{start_num + i}"
                                else:
                                    filename_stem = Path(file_path).stem
                                    
                                self._generate_single_vcf_file(unique_numbers, output_folder, filename_stem)
                                self.progress_var.set((i + 1) / len(files) * 100)
            
            self.progress_var.set(100)
            self.status_label.config(text=f"Conversion complete!")
            messagebox.showinfo("Success", "Conversion completed successfully!")
            
        except Exception as e:
            self.logger.error(f"Error in conversion: {e}")
            messagebox.showerror("Error", f"Conversion failed: {str(e)}")
        finally:
            self.progress_var.set(0)
            self.status_label.config(text="Ready")
            
    def _generate_single_vcf_file(self, numbers, output_folder, filename_stem):
        """Generate a single VCF file without splitting"""
        contact_name = self.contact_name_entry.get() or "Contact"
        add_flags = self.add_flags_var.get()
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder, exist_ok=True)
            
        output_path = os.path.join(output_folder, f"{filename_stem}.vcf")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, number in enumerate(numbers, 1):
                flag = self.get_country_flag(number) if add_flags else ""
                full_name = f"{flag} {contact_name}_{i:03d}" if flag else f"{contact_name}_{i:03d}"
                
                f.write("BEGIN:VCARD\n")
                f.write("VERSION:3.0\n")
                f.write(f"N:{full_name};;;\n")
                f.write(f"FN:{full_name}\n")
                f.write(f"TEL;TYPE=CELL:+{number}\n")
                f.write("END:VCARD\n")
                
        self.logger.info(f"Created single VCF file: {output_path} with {len(numbers)} contacts")

    
    def _generate_single_vcf_file(self, numbers, output_folder, filename_stem):
        """Generate a single VCF file without splitting"""
        contact_name = self.contact_name_entry.get() or "Contact"
        add_flags = self.add_flags_var.get()
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder, exist_ok=True)
            
        output_path = os.path.join(output_folder, f"{filename_stem}.vcf")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, number in enumerate(numbers, 1):
                flag = self.get_country_flag(number) if add_flags else ""
                full_name = f"{flag} {contact_name}_{i:03d}" if flag else f"{contact_name}_{i:03d}"
                
                f.write("BEGIN:VCARD\n")
                f.write("VERSION:3.0\n")
                f.write(f"N:{full_name};;;\n")
                f.write(f"FN:{full_name}\n")
                f.write(f"TEL;TYPE=CELL:+{number}\n")
                f.write("END:VCARD\n")
                
        self.logger.info(f"Created single VCF file: {output_path} with {len(numbers)} contacts")
    
    def _filter_numbers(self, numbers):
        """Filter and validate a list of numbers"""
        unique_numbers = []
        seen = set()
        for number in numbers:
            if number not in seen:
                if self.validate_numbers_var.get():
                    is_valid, _ = self.validate_phone_number(number)
                    if is_valid:
                        unique_numbers.append(number)
                else:
                    unique_numbers.append(number)
                seen.add(number)
        return unique_numbers
    
    def _generate_vcf_files(self, numbers, output_folder, prefix=None, start_num=None):
        """Generate VCF files from phone numbers with splitting"""
        base_filename = self.output_vcf_entry.get()
        contact_name = self.contact_name_entry.get() or "Contact"
        add_flags = self.add_flags_var.get()
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder, exist_ok=True)
        
        # Determine chunk size based on split mode or automatic calculation
        if self.split_size_mode.get() == "contacts":
            try:
                chunk_size = max(1, int(self.split_size_entry.get()))
            except ValueError:
                chunk_size = self.settings['default_split_size']
        else: # split_size_mode is "files"
            try:
                num_files = max(1, int(self.split_size_entry.get()))
            except ValueError:
                num_files = 1 # Fallback to 1 file
            chunk_size = len(numbers) // num_files
            remainder = len(numbers) % num_files
            
        chunks = []
        if self.split_size_mode.get() == "contacts":
            chunks = [numbers[i:i + chunk_size] for i in range(0, len(numbers), chunk_size)]
        else:
            start_idx = 0
            for i in range(num_files):
                size = chunk_size + (1 if i < remainder else 0)
                chunks.append(numbers[start_idx:start_idx + size])
                start_idx += size
        
        # Determine the starting number for file naming
        if prefix:
            file_counter = start_num
        else:
            try:
                file_counter = int(self.start_num_entry.get())
            except ValueError:
                file_counter = 1
        
        contact_counter = 1
        
        for file_idx, chunk in enumerate(chunks):
            if not chunk:
                continue
            
            # --- Perubahan di sini: Menggunakan prefix dan file_counter yang baru ---
            if prefix:
                filename = f"{prefix}{file_counter}"
                file_counter += 1
            elif '^' in base_filename:
                filename = base_filename.replace('^', str(file_counter))
                file_counter += 1
            else:
                filename = f"{Path(base_filename).stem}_{file_counter}"
                file_counter += 1
            
            if not filename.endswith('.vcf'):
                filename += '.vcf'
            
            filepath = os.path.join(output_folder, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                if self.contact_number_mode.get() == "per_file":
                    current_contact_idx = 1
                else:
                    current_contact_idx = contact_counter
                
                for number in chunk:
                    flag = self.get_country_flag(number) if add_flags else ""
                    full_name = f"{flag} {contact_name}_{current_contact_idx:03d}" if flag else f"{contact_name}_{current_contact_idx:03d}"
                    
                    f.write("BEGIN:VCARD\n")
                    f.write("VERSION:3.0\n")
                    f.write(f"N:{full_name};;;\n")
                    f.write(f"FN:{full_name}\n")
                    f.write(f"TEL;TYPE=CELL:+{number}\n")
                    f.write("END:VCARD\n")
                    
                    current_contact_idx += 1
                
                if self.contact_number_mode.get() == "continuous":
                    contact_counter = current_contact_idx
            
            self.logger.info(f"Created VCF file: {filepath} with {len(chunk)} contacts")
    
    def _generate_single_vcf_file(self, numbers, output_folder, filename_stem):
        """Generate a single VCF file without splitting"""
        contact_name = self.contact_name_entry.get() or "Contact"
        add_flags = self.add_flags_var.get()
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder, exist_ok=True)
            
        output_path = os.path.join(output_folder, f"{filename_stem}.vcf")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, number in enumerate(numbers, 1):
                flag = self.get_country_flag(number) if add_flags else ""
                full_name = f"{flag} {contact_name}_{i:03d}" if flag else f"{contact_name}_{i:03d}"
                
                f.write("BEGIN:VCARD\n")
                f.write("VERSION:3.0\n")
                f.write(f"N:{full_name};;;\n")
                f.write(f"FN:{full_name}\n")
                f.write(f"TEL;TYPE=CELL:+{number}\n")
                f.write("END:VCARD\n")
                
        self.logger.info(f"Created single VCF file: {output_path} with {len(numbers)} contacts")

    def clear_inputs(self):
        """Clear all input fields and settings in the TXT to VCF tab"""
        # Clear main input fields
        self.txt_files_entry.delete(0, tk.END)
        self.number_text_area.delete("1.0", tk.END)

        # Clear settings fields
        self.contact_name_entry.delete(0, tk.END)
        self.contact_name_entry.insert(0, self.settings['default_contact_name'])
        
        self.start_num_entry.delete(0, tk.END)
        self.start_num_entry.insert(0, "1")
        
        self.split_size_entry.delete(0, tk.END)
        self.split_size_entry.insert(0, str(self.settings['default_split_size']))
        
        self.output_vcf_entry.delete(0, tk.END)
        self.output_vcf_entry.insert(0, "Contact^")
        
        self.output_folder_entry.delete(0, tk.END)
        self.output_folder_entry.insert(0, self.settings['last_output_folder'])

        # Reset radio and check buttons to default state
        self.processing_mode.set("merge_all")
        self.contact_number_mode.set("continuous")
        self.split_size_mode.set("contacts")
        self.add_flags_var.set(self.settings['auto_add_flags'])
        self.validate_numbers_var.set(True)

        # Update number count and toggle split settings visibility
        self.update_number_count()
        self.toggle_split_inputs()
    
    # VCF to TXT conversion methods
    def add_vcf_files(self):
        """Add VCF files to batch list"""
        files = filedialog.askopenfilenames(
            title="Select VCF Files",
            filetypes=[("VCF files", "*.vcf")]
        )
        for file in files:
            if file not in self.vcf_listbox.get(0, tk.END):
                self.vcf_listbox.insert(tk.END, file)
    
    def remove_selected_vcf(self):
        """Remove selected VCF files from batch list"""
        selection = self.vcf_listbox.curselection()
        if selection:
            for i in reversed(selection):
                self.vcf_listbox.delete(i)
    
    def convert_batch_vcf(self):
        """Convert batch of VCF files to a single TXT file"""
        files = list(self.vcf_listbox.get(0, tk.END))
        if not files:
            messagebox.showerror("Error", "No VCF files selected for batch conversion.")
            return
        
        output_dir = filedialog.askdirectory(title="Select Output Directory")
        if not output_dir:
            return
        
        try:
            all_numbers = set()
            for file_path in files:
                if os.path.exists(file_path):
                    numbers = self.extract_phone_numbers_from_vcf(file_path)
                    all_numbers.update(numbers)
            
            if not all_numbers:
                messagebox.showinfo("Info", "No phone numbers found in the selected files.")
                return
            
            total_unique_numbers = len(all_numbers)
            output_filename = f"{total_unique_numbers}.txt"
            output_path = os.path.join(output_dir, output_filename)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                for number in sorted(list(all_numbers)):
                    f.write(f"{number}\n")
            
            messagebox.showinfo("Success", 
                              f"Successfully extracted {total_unique_numbers} unique numbers to {output_filename}")
            self.logger.info(f"Batch VCF conversion completed to single TXT file: {output_path}")
            
        except Exception as e:
            self.logger.error(f"Batch conversion failed: {e}")
            messagebox.showerror("Error", f"Batch conversion failed: {str(e)}")
    
    # Split and merge methods
    def split_file(self, file_type):
        """Split a file (VCF or TXT) into smaller files based on user's choice."""
        if file_type == 'vcf':
            file_path = self.split_vcf_entry.get()
            item_name = "contacts"
        elif file_type == 'txt':
            file_path = self.split_txt_entry.get()
            item_name = "lines"
        else:
            return

        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", f"Please select a valid {file_type.upper()} file.")
            return

        split_mode = self.split_mode_var.get()
        
        try:
            if split_mode == "contacts" or split_mode == "lines":
                value_entry = self.contacts_per_file_entry if file_type == 'vcf' else self.lines_per_file_entry
                value = int(value_entry.get())
                if value <= 0:
                    raise ValueError(f"{item_name} per file must be greater than 0")
                split_by_count = True
            elif split_mode == "files":
                value_entry = self.contacts_per_file_entry if file_type == 'vcf' else self.lines_per_file_entry
                num_files = int(value_entry.get())
                if num_files <= 0:
                    raise ValueError("Number of files must be greater than 0")
                split_by_count = False
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        output_dir = filedialog.askdirectory(title="Select Output Directory")
        if not output_dir:
            return

        try:
            if file_type == 'vcf':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                items = re.split(r'END:VCARD\s*', content, flags=re.IGNORECASE)
                items = [item.strip() for item in items if item.strip() and 'BEGIN:VCARD' in item.upper()]
                suffix = 'vcf'
            else: # file_type == 'txt'
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    items = f.readlines()
                suffix = 'txt'
            
            if not items:
                messagebox.showinfo("Info", "The file is empty or contains no valid entries.")
                return

            if split_by_count:
                # Split by number of items per file
                chunks = [items[i:i + value] for i in range(0, len(items), value)]
            else:
                # Split by number of files
                total_items = len(items)
                chunk_size = total_items // num_files
                remainder = total_items % num_files
                chunks = []
                start_idx = 0
                for i in range(num_files):
                    size = chunk_size + (1 if i < remainder else 0)
                    chunks.append(items[start_idx:start_idx + size])
                    start_idx += size

            base_name = Path(file_path).stem
            num_generated_files = 0

            for i, chunk in enumerate(chunks, 1):
                if not chunk: continue
                output_filename = f"{base_name}_{i}.{suffix}"
                output_path = os.path.join(output_dir, output_filename)

                with open(output_path, 'w', encoding='utf-8') as f:
                    if file_type == 'vcf':
                        for vcard in chunk:
                            f.write(vcard)
                            if not vcard.upper().endswith('END:VCARD'):
                                f.write("\nEND:VCARD")
                            f.write("\n")
                    else:
                        f.writelines(chunk)

                num_generated_files += 1

            messagebox.showinfo("Success",
                              f"Successfully split {len(items)} {item_name} into {num_generated_files} files.")
            self.logger.info(f"Split {file_path} into {num_generated_files} files.")

        except Exception as e:
            self.logger.error(f"Error splitting {file_type.upper()}: {e}")
            messagebox.showerror("Error", f"Failed to split {file_type.upper()} file: {str(e)}")
    
    def add_merge_vcf_files(self):
        """Add VCF files to merge list"""
        files = filedialog.askopenfilenames(
            title="Select VCF Files to Merge",
            filetypes=[("VCF files", "*.vcf")]
        )
        for file in files:
            if file not in self.merge_listbox.get(0, tk.END):
                self.merge_listbox.insert(tk.END, file)
    
    def add_merge_txt_files(self):
        """Add TXT files to merge list"""
        files = filedialog.askopenfilenames(
            title="Select TXT Files to Merge",
            filetypes=[("Text files", "*.txt")]
        )
        for file in files:
            if file not in self.merge_listbox.get(0, tk.END):
                self.merge_listbox.insert(tk.END, file)
    
    def remove_merge_files(self):
        """Remove selected files from merge list"""
        selection = self.merge_listbox.curselection()
        if selection:
            for i in reversed(selection):
                self.merge_listbox.delete(i)
    
    def merge_files(self):
        """Merge selected files"""
        files = list(self.merge_listbox.get(0, tk.END))
        if not files:
            messagebox.showerror("Error", "Please add files to merge.")
            return
        
        output_filename = self.merge_output_entry.get().strip()
        if not output_filename:
            messagebox.showerror("Error", "Please specify an output filename.")
            return
        
        output_path = filedialog.asksaveasfilename(
            title="Save merged file as",
            initialfile=output_filename,
            filetypes=[
                ("VCF files", "*.vcf"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if not output_path:
            return
        
        try:
            all_data = []
            seen_numbers = set() if self.remove_duplicates_var.get() else None
            is_vcf_output = output_path.lower().endswith('.vcf')
            
            for file_path in files:
                if not os.path.exists(file_path):
                    self.logger.warning(f"File not found: {file_path}")
                    continue
                
                if file_path.lower().endswith('.vcf'):
                    if self.remove_duplicates_var.get():
                        numbers = self.extract_phone_numbers_from_vcf(file_path)
                        for num in numbers:
                            if num not in seen_numbers:
                                all_data.append(num)
                                seen_numbers.add(num)
                    else:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            all_data.append(f.read())
                
                elif file_path.lower().endswith('.txt'):
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        if self.remove_duplicates_var.get():
                            numbers = self.extract_numbers_from_text(f.read())
                            for num in numbers:
                                if num not in seen_numbers:
                                    all_data.append(num)
                                    seen_numbers.add(num)
                        else:
                            all_data.append(f.read())
            
            # Write merged file
            with open(output_path, 'w', encoding='utf-8') as f:
                if self.remove_duplicates_var.get():
                    if is_vcf_output:
                        for i, number in enumerate(all_data, 1):
                            f.write("BEGIN:VCARD\n")
                            f.write("VERSION:3.0\n")
                            f.write(f"N:Contact_{i:03d};;;\n")
                            f.write(f"FN:Contact_{i:03d}\n")
                            f.write(f"TEL;TYPE=CELL:+{number}\n")
                            f.write("END:VCARD\n")
                    else:
                        for number in all_data:
                            f.write(f"{number}\n")
                else:
                    for data in all_data:
                        f.write(data)
                        if not data.endswith('\n'):
                            f.write('\n')
            
            item_count = len(all_data) if self.remove_duplicates_var.get() else sum(len(d) for d in all_data)
            messagebox.showinfo("Success", 
                              f"Successfully merged {len(files)} files.\n"
                              f"Total items: {item_count}")
            
        except Exception as e:
            self.logger.error(f"Error merging files: {e}")
            messagebox.showerror("Error", f"Failed to merge files: {str(e)}")
    
    def browse_add_vcf_file(self):
        """Browse for one or more VCF files to add numbers to"""
        file_paths = filedialog.askopenfilenames(
            title="Select VCF Files to Add Numbers To",
            filetypes=[("VCF files", "*.vcf")]
        )
        for file_path in file_paths:
            if file_path not in self.add_vcf_listbox.get(0, tk.END):
                self.add_vcf_listbox.insert(tk.END, file_path)

    def remove_add_vcf_file(self):
        """Remove selected VCF files from the add-numbers list"""
        selection = self.add_vcf_listbox.curselection()
        if selection:
            for i in reversed(selection):
                self.add_vcf_listbox.delete(i)

    def add_numbers_to_vcf(self):
        """Add new numbers to one or more existing VCF files (prepended at the top)"""
        target_vcf_paths = list(self.add_vcf_listbox.get(0, tk.END))
        new_numbers_text = self.add_numbers_text.get("1.0", tk.END).strip()

        if not target_vcf_paths:
            messagebox.showerror("Error", "Please add at least one VCF file.")
            return

        new_numbers = self.extract_numbers_from_text(new_numbers_text)
        if not new_numbers:
            messagebox.showwarning("Warning", "No new numbers found to add.")
            return

        naming_mode = self.add_naming_mode.get()
        if naming_mode == "custom":
            custom_name = self.add_custom_name_entry.get().strip()
            if not custom_name:
                messagebox.showerror("Error", "Please enter a custom contact name.")
                return

        success_count = 0
        failed_files = []

        try:
            for target_vcf_path in target_vcf_paths:
                if not os.path.exists(target_vcf_path):
                    failed_files.append(Path(target_vcf_path).name)
                    continue

                try:
                    # Determine naming
                    if naming_mode == "pattern":
                        prefix, last_number = self._get_vcf_naming_pattern(target_vcf_path)
                        if not prefix:
                            failed_files.append(f"{Path(target_vcf_path).name} (no pattern)")
                            continue
                        contact_name = prefix
                        current_number = last_number + 1
                    else:
                        contact_name = custom_name
                        current_number = 1

                    # Build new vcard block to prepend
                    new_vcards = []
                    for number in new_numbers:
                        flag = ""
                        if self.add_flags_var_merge.get():
                            flag = self.get_country_flag(number)

                        if naming_mode == "pattern":
                            full_name = f"{contact_name}{current_number:03d}"
                        else:
                            full_name = f"{contact_name}_{current_number:03d}"

                        if flag and flag != '🌐':
                            full_name = f"{flag} {full_name}"

                        new_vcards.append(
                            f"BEGIN:VCARD\nVERSION:3.0\nN:{full_name};;;\nFN:{full_name}\nTEL;TYPE=CELL:+{number}\nEND:VCARD\n"
                        )
                        current_number += 1

                    # Read existing content
                    with open(target_vcf_path, 'r', encoding='utf-8', errors='ignore') as f:
                        existing_content = f.read()

                    # Write new contacts at top, then existing content
                    with open(target_vcf_path, 'w', encoding='utf-8') as f:
                        for vcard in new_vcards:
                            f.write(vcard)
                        f.write(existing_content)

                    success_count += 1

                except Exception as e:
                    self.logger.error(f"Error processing {target_vcf_path}: {e}")
                    failed_files.append(Path(target_vcf_path).name)

            # Result message
            msg = f"Successfully added {len(new_numbers)} numbers to {success_count} file(s)."
            if failed_files:
                msg += f"\n\nFailed files:\n" + "\n".join(failed_files)
                messagebox.showwarning("Done with warnings", msg)
            else:
                messagebox.showinfo("Success", msg)

            self.add_numbers_text.delete("1.0", tk.END)

        except Exception as e:
            self.logger.error(f"Error adding numbers to VCF: {e}")
            messagebox.showerror("Error", f"Failed to add numbers: {str(e)}")
            
    def _get_vcf_naming_pattern(self, file_path):
        """Helper function to find the most common naming pattern and last number in a VCF."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # Find all FN (Full Name) entries and clean up
            names = re.findall(r'FN:([^\n\r]+)', content, re.IGNORECASE)
            names = [re.sub(r'[\U0001F1E6-\U0001F1FF\U0001F300-\U0001F5FF\U00002600-\U000026FF]', '', name).strip() for name in names]

            # Use a regex to find prefixes and numbers
            name_counts = defaultdict(int)
            last_numbers = defaultdict(int)
            
            for name in names:
                # Pola yang lebih fleksibel untuk nama dan nomor
                match = re.search(r'(.+?)(\d+)$', name)
                if match:
                    prefix = match.group(1).strip()
                    number = int(match.group(2))
                    name_counts[prefix] += 1
                    last_numbers[prefix] = max(last_numbers[prefix], number)
                else:
                    name_counts['(No Number)'] += 1
            
            # Find the most common prefix
            if not name_counts:
                return None, 0
                
            most_common_prefix = max(name_counts, key=name_counts.get)
            
            if most_common_prefix == '(No Number)':
                return None, 0
            
            return most_common_prefix, last_numbers[most_common_prefix]

        except Exception as e:
            self.logger.error(f"Error getting VCF naming pattern: {e}")
            return None, 0
    
    # Category conversion methods
    def convert_categories(self):
        """Convert category-based contacts"""
        output_folder = self.category_folder_entry.get()
        if not output_folder:
            messagebox.showerror("Error", "Please select an output folder.")
            return
        
        category_data = [
            ('ADMIN', self.admin_name_entry.get(), self.admin_text.get("1.0", tk.END).strip()),
            ('NAVY', self.navy_name_entry.get(), self.navy_text.get("1.0", tk.END).strip()),
            ('Member', self.member_name_entry.get(), self.member_text.get("1.0", tk.END).strip())
        ]
        
        # Pisahkan nomor per kategori untuk penomoran independen
        processed_data = []
        for category, name, text in category_data:
            numbers = self.extract_numbers_from_text(text)
            if numbers:
                unique_numbers = self._filter_numbers(numbers)
                if unique_numbers:
                    processed_data.append({'category': category, 'name': name, 'numbers': unique_numbers})
        
        if not processed_data:
            messagebox.showwarning("Warning", "No valid phone numbers found in any category.")
            return
        
        # Tentukan nama file output berdasarkan input pengguna atau default
        custom_filename = self.category_output_entry.get().strip()
        
        if custom_filename:
            output_filename = custom_filename + ".vcf"
        else:
            filled_categories = [data['category'] for data in processed_data]
            if len(filled_categories) == 1:
                output_filename = f"{filled_categories[0]}.vcf"
            else:
                output_filename = "_".join(filled_categories) + ".vcf"
        
        output_path = os.path.join(output_folder, output_filename)
        
        try:
            os.makedirs(output_folder, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                contact_counter = 1
                for data in processed_data:
                    for i, number in enumerate(data['numbers'], 1):
                        flag = self.get_country_flag(number) if self.category_flags_var.get() else ""
                        contact_name = f"{flag} {data['name']}_{i:03d}" if flag else f"{data['name']}_{i:03d}"
                        
                        f.write("BEGIN:VCARD\n")
                        f.write("VERSION:3.0\n")
                        f.write(f"N:{contact_name};;;\n")
                        f.write(f"FN:{contact_name}\n")
                        f.write(f"TEL;TYPE=CELL:+{number}\n")
                        f.write("END:VCARD\n")
                        
            messagebox.showinfo("Success", 
                                f"Category conversion completed!\n"
                                f"File created: {output_filename}\n"
                                f"Total contacts: {sum(len(d['numbers']) for d in processed_data)}")
            self.logger.info(f"Created category VCF: {output_path} with {sum(len(d['numbers']) for d in processed_data)} contacts")
                
        except Exception as e:
            self.logger.error(f"Category conversion failed: {e}")
            messagebox.showerror("Error", f"Category conversion failed: {str(e)}")
    
    def clear_categories(self):
        """Clear all category inputs and names"""
        self.admin_text.delete("1.0", tk.END)
        self.navy_text.delete("1.0", tk.END)
        self.member_text.delete("1.0", tk.END)
        self.admin_name_entry.delete(0, tk.END)
        self.admin_name_entry.insert(0, "ADMIN")
        self.navy_name_entry.delete(0, tk.END)
        self.navy_name_entry.insert(0, "NAVY")
        self.member_name_entry.delete(0, tk.END)
        self.member_name_entry.insert(0, "MEMBER")
    
    # Validation methods
    def add_validation_files(self):
        """Add files to validation list"""
        files = filedialog.askopenfilenames(
            title="Select Files to Validate",
            filetypes=[
                ("All supported", "*.vcf;*.txt"),
                ("VCF files", "*.vcf"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        for file in files:
            if file not in self.validation_listbox.get(0, tk.END):
                self.validation_listbox.insert(tk.END, file)
    
    def clear_validation_files(self):
        """Clear validation file list"""
        self.validation_listbox.delete(0, tk.END)
        self.validation_results.delete("1.0", tk.END)
    
    def validate_and_check_duplicates(self):
        """Validate phone numbers and check for duplicates"""
        files_to_validate = list(self.validation_listbox.get(0, tk.END))
        if not files_to_validate:
            messagebox.showerror("Error", "Please add files to validate.")
            return
        
        self.validation_results.delete("1.0", tk.END)
        
        try:
            all_numbers = defaultdict(list)
            
            # Extract numbers from all files
            for file_path in files_to_validate:
                if not os.path.exists(file_path):
                    self.validation_results.insert(tk.END, f"WARNING: File not found - {file_path}\n\n")
                    continue
                
                numbers = []
                file_name = Path(file_path).name
                
                if file_path.lower().endswith('.vcf'):
                    numbers = self.extract_phone_numbers_from_vcf(file_path)
                elif file_path.lower().endswith('.txt'):
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        numbers = self.extract_numbers_from_text(f.read())
                
                for number in numbers:
                    all_numbers[number].append(file_name)
            
            # Generate results
            total_unique = len(all_numbers)
            total_duplicates = sum(1 for sources in all_numbers.values() if len(sources) > 1)
            
            self.validation_results.insert(tk.END, "=== VALIDATION RESULTS ===\n\n")
            self.validation_results.insert(tk.END, f"Files analyzed: {len(files_to_validate)}\n")
            self.validation_results.insert(tk.END, f"Unique numbers found: {total_unique}\n")
            self.validation_results.insert(tk.END, f"Duplicate numbers: {total_duplicates}\n\n")
            
            # Show duplicates
            if total_duplicates > 0:
                self.validation_results.insert(tk.END, "=== DUPLICATE NUMBERS ===\n\n")
                for number, sources in all_numbers.items():
                    if len(sources) > 1:
                        self.validation_results.insert(tk.END, f"📱 +{number}\n")
                        for source in sources:
                            self.validation_results.insert(tk.END, f"   → {source}\n")
                        self.validation_results.insert(tk.END, "\n")
            else:
                self.validation_results.insert(tk.END, "✅ No duplicate numbers found!\n\n")
            
            # Validate numbers
            self.validation_results.insert(tk.END, "=== VALIDATION CHECK ===\n\n")
            invalid_count = 0
            
            for number in all_numbers.keys():
                is_valid, reason = self.validate_phone_number(number)
                if not is_valid:
                    self.validation_results.insert(tk.END, f"❌ Invalid: +{number} ({reason})\n")
                    invalid_count += 1
            
            if invalid_count == 0:
                self.validation_results.insert(tk.END, "✅ All numbers appear to be valid!\n")
            else:
                self.validation_results.insert(tk.END, f"\n⚠️  Found {invalid_count} invalid numbers\n")
            
            messagebox.showinfo("Validation Complete", 
                              f"Validation completed!\n"
                              f"Unique numbers: {total_unique}\n"
                              f"Duplicates: {total_duplicates}\n"
                              f"Invalid: {invalid_count}")
            
        except Exception as e:
            self.logger.error(f"Error during validation: {e}")
            messagebox.showerror("Error", f"Validation failed: {str(e)}")
    
    def export_validation_results(self):
        """Export validation results to file"""
        content = self.validation_results.get("1.0", tk.END).strip()
        if not content:
            messagebox.showerror("Error", "No results to export.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Validation Results",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"CV Tools Validation Results\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(content)
                
                messagebox.showinfo("Success", f"Results exported to {Path(file_path).name}")
                
            except Exception as e:
                self.logger.error(f"Error exporting results: {e}")
                messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    # Statistics methods
    def analyze_file(self):
        """Analyze file for statistics"""
        file_path = self.stats_file_entry.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid file to analyze.")
            return
        
        self.stats_text.delete("1.0", tk.END)
        self.country_text.delete("1.0", tk.END)
        
        try:
            file_stats = os.stat(file_path)
            file_name = Path(file_path).name
            file_size = file_stats.st_size
            
            # Extract numbers
            numbers = []
            total_lines = 0
            
            if file_path.lower().endswith('.vcf'):
                numbers = self.extract_phone_numbers_from_vcf(file_path)
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    total_lines = len(f.readlines())
            elif file_path.lower().endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    total_lines = len(content.splitlines())
                    numbers = self.extract_numbers_from_text(content)
            
            # Basic statistics
            unique_numbers = list(set(numbers))
            duplicate_count = len(numbers) - len(unique_numbers)
            
            # Country distribution
            country_counts = defaultdict(int)
            for number in unique_numbers:
                clean_num = re.sub(r'[^\d]', '', number)
                found = False
                
                for length in [4, 3, 2, 1]:
                    if len(clean_num) >= length:
                        code = clean_num[:length]
                        if code in self.COUNTRY_FLAGS:
                            country_counts[code] += 1
                            found = True
                            break
                
                if not found:
                    country_counts['Unknown'] += 1
            
            # Display basic statistics
            self.stats_text.insert(tk.END, "=== BASIC STATISTICS ===\n\n")
            self.stats_text.insert(tk.END, f"File Name: {file_name}\n")
            self.stats_text.insert(tk.END, f"File Size: {file_size / 1024:.2f} KB\n")
            self.stats_text.insert(tk.END, f"Total Lines: {total_lines}\n")
            self.stats_text.insert(tk.END, f"Total Numbers: {len(numbers)}\n")
            self.stats_text.insert(tk.END, f"Unique Numbers: {len(unique_numbers)}\n")
            self.stats_text.insert(tk.END, f"Duplicates: {duplicate_count}\n")
            self.stats_text.insert(tk.END, f"Modified: {datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Validation summary
            valid_count = 0
            for number in unique_numbers:
                is_valid, _ = self.validate_phone_number(number)
                if is_valid:
                    valid_count += 1
            
            invalid_count = len(unique_numbers) - valid_count
            self.stats_text.insert(tk.END, "=== VALIDATION SUMMARY ===\n\n")
            self.stats_text.insert(tk.END, f"Valid Numbers: {valid_count}\n")
            self.stats_text.insert(tk.END, f"Invalid Numbers: {invalid_count}\n")
            self.stats_text.insert(tk.END, f"Validation Rate: {valid_count/len(unique_numbers)*100:.1f}%\n" if unique_numbers else "Validation Rate: 0%\n")
            
            # Display country distribution
            self.country_text.insert(tk.END, "=== COUNTRY DISTRIBUTION ===\n\n")
            
            if country_counts:
                sorted_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)
                
                for code, count in sorted_countries:
                    if code == 'Unknown':
                        flag = '🌐'
                        country_name = 'Unknown'
                    else:
                        flag = self.COUNTRY_FLAGS.get(code, '🌐')
                        country_name = f"Code +{code}"
                    
                    percentage = count / len(unique_numbers) * 100 if unique_numbers else 0
                    self.country_text.insert(tk.END, f"{flag} {country_name}\n")
                    self.country_text.insert(tk.END, f"   Count: {count} ({percentage:.1f}%)\n\n")
            else:
                self.country_text.insert(tk.END, "No country data available.\n")
            
        except Exception as e:
            self.logger.error(f"Error analyzing file: {e}")
            messagebox.showerror("Error", f"Analysis failed: {str(e)}")
    
    # Menu and utility methods
    def new_session(self):
        """Start a new session by clearing all inputs"""
        # Clear TXT to VCF tab
        self.txt_files_entry.delete(0, tk.END)
        self.number_text_area.delete("1.0", tk.END)
        self.contact_name_entry.delete(0, tk.END)
        self.output_vcf_entry.delete(0, tk.END)
        self.start_num_entry.delete(0, tk.END)
        self.start_num_entry.insert(0, "1")
        self.split_size_entry.delete(0, tk.END)
        self.split_size_entry.insert(0, str(self.settings['default_split_size']))
        self.processing_mode.set("merge_all")
        self.toggle_split_inputs()
        
        # Clear VCF to TXT tab
        self.vcf_listbox.delete(0, tk.END)
        
        # Clear split/merge tab
        self.split_vcf_entry.delete(0, tk.END)
        self.split_txt_entry.delete(0, tk.END)
        self.merge_listbox.delete(0, tk.END)
        self.merge_output_entry.delete(0, tk.END)
        self.contacts_per_file_entry.delete(0, tk.END)
        self.contacts_per_file_entry.insert(0, "100")
        self.lines_per_file_entry.delete(0, tk.END)
        self.lines_per_file_entry.insert(0, "1000")
        
        # Clear categories
        self.clear_categories()
        self.category_folder_entry.delete(0, tk.END)
        
        # Clear validation
        self.clear_validation_files()
        
        # Clear statistics
        self.stats_file_entry.delete(0, tk.END)
        self.stats_text.delete("1.0", tk.END)
        self.country_text.delete("1.0", tk.END)
        
        # Reset counters
        self.update_number_count()
        
        # Reset status
        self.status_label.config(text="Ready - New session started")
        self.progress_var.set(0)
        
        self.load_ui_settings()
        self.logger.info("Started new session")
    
    def open_phone_validator(self):
        """Open phone validator tab"""
        self.notebook.select(self.tabs['validation'])
    
    def show_statistics(self):
        """Show statistics tab"""
        self.notebook.select(self.tabs['statistics'])
    
    def show_help(self):
        """Show help dialog"""
        help_text = """CV Tools Professional - Compact Edition

MAIN FEATURES:

📱 TXT → VCF CONVERTER
• Convert phone numbers from text files to VCF contact format
• Support for direct input or file selection
• Configurable contact naming and numbering
• Country flag detection (optional)
• Smart file splitting options
• Phone number validation

📇 VCF → TXT CONVERTER
• Extract phone numbers from VCF files
• Single file or batch conversion
• Preserves original number format

✂️ SPLIT & MERGE OPERATIONS
• Split large VCF/TXT files into smaller chunks
• Merge multiple files with duplicate removal
• Flexible splitting options (by count or file number)

👥 CATEGORY CONVERTER
• Create organized contact groups (Admin, Navy, Member)
• Separate VCF files for each category
• Custom naming for each group

✅ VALIDATION & ANALYSIS
• Validate phone number formats
• Detect duplicate numbers across files
• Comprehensive validation reports

📊 FILE ANALYTICS
• Detailed file statistics
• Country code distribution analysis
• Number format validation summary

TIPS:
• Use '^' in filenames for number position
• Enable validation to filter invalid numbers
• Use country flags for better organization
• Check validation tab to find duplicates
• Analytics tab provides insights into contact data

For technical support, check the About section.
"""
        
        help_window = tk.Toplevel(self.root)
        help_window.title("User Guide")
        help_window.geometry("600x500")  # Smaller
        help_window.configure(bg='#1a1a1a')
        help_window.transient(self.root)
        help_window.grab_set()
        
        # Content
        content_frame = ttk.Frame(help_window, padding="15")
        content_frame.pack(fill='both', expand=True)
        
        help_text_widget = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            bg='#2d2d2d',
            fg='#ffffff',
            font=('Segoe UI', 8),
            insertbackground='#007acc'
        )
        help_text_widget.pack(fill='both', expand=True, pady=(0, 10))
        help_text_widget.insert("1.0", help_text)
        help_text_widget.config(state='disabled')
        
        # Close button
        ttk.Button(content_frame, 
                  text="Close", 
                  command=help_window.destroy).pack()
    
    def show_about(self):
        """Show about dialog"""
        about_text = """CV Tools Professional - Compact Edition

Enhanced and Optimized for Small Screens

A comprehensive contact file management solution featuring:
• Modern, compact interface optimized for laptops
• Advanced VCF/TXT conversion capabilities
• Intelligent phone number validation
• Batch processing and file operations
• Country code detection with flags
• Duplicate detection and removal
• Comprehensive file analytics

Built with Python and Tkinter
Designed for efficiency and ease of use on smaller displays

© 2024 - Professional Contact Management Tools"""
        
        messagebox.showinfo("About CV Tools", about_text)
    
    def load_ui_settings(self):
        """Load saved settings into UI components"""
        # Load contact name
        if self.settings['default_contact_name']:
            self.contact_name_entry.insert(0, self.settings['default_contact_name'])
        
        # Load output folder
        if self.settings['last_output_folder']:
            self.output_folder_entry.insert(0, self.settings['last_output_folder'])
            self.category_folder_entry.insert(0, self.settings['last_output_folder'])
        
        # # Set default filename
        # self.output_vcf_entry.insert(0, "")
        # self.merge_output_entry.insert(0, "merged_contacts.vcf")
        
        # Update number count
        self.update_number_count()
    
    def on_closing(self):
        """Handle application closing"""
        try:
            # Update settings
            self.settings['default_contact_name'] = self.contact_name_entry.get()
            self.settings['last_output_folder'] = self.output_folder_entry.get()
            self.settings['auto_add_flags'] = self.add_flags_var.get()
            self.settings['default_split_size'] = self.split_size_entry.get()
            
            # Save settings
            self.save_settings()
            
            self.logger.info("Application closed gracefully")
        except Exception as e:
            self.logger.error(f"Error during closing: {e}")
        finally:
            self.root.destroy()

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = CVToolsApp(root)
    
    # Bind closing event
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Keyboard shortcuts
    root.bind('<Control-n>', lambda e: app.new_session())
    root.bind('<Control-s>', lambda e: app.save_settings())
    
    # Center window on screen - optimized for smaller laptops
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (1024 // 2)
    y = (root.winfo_screenheight() // 2) - (650 // 2)
    root.geometry(f"1024x650+{x}+{y}")
    
    # Start the application
    root.mainloop()

if __name__ == "__main__":
    main()