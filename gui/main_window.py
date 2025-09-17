"""
Main GUI Window for Amazon Web Scraper
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import webbrowser

from gui.browser_widget import BrowserWidget
from gui.data_grid import DataGrid
from gui.theme_manager import ThemeManager
from scraper.amazon_scraper import AmazonScraper
from data.manager import DataManager
from data.exporter import ExcelExporter


class MainWindow:
    def __init__(self, root):
        self.root = root

        # Initialize theme manager first
        self.theme_manager = ThemeManager(root)

        self.setup_window()

        # Initialize components
        self.data_manager = DataManager()
        self.scraper = AmazonScraper()
        self.exporter = ExcelExporter()

        # Current table name
        self.current_table = None

        self.create_menu()
        self.create_toolbar()
        self.create_main_layout()

        # Create default table
        self.create_new_table()
        
        # Apply initial theme to combobox after everything is set up
        # Use after() to ensure the widget is fully created before applying theme
        self.root.after(100, self._apply_combobox_theme)
        self.root.after(150, self._apply_theme_combobox_theme)

    def setup_window(self):
        """Configure the main window with modern styling"""
        self.root.title("✨ Amazon Web Scraper")
        self.root.geometry("1400x800")
        self.root.minsize(1000, 600)

        # Set window icon and style
        try:
            self.root.state('zoomed')  # Maximize on Windows
        except:
            pass

        # Configure grid weights for resizing
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Apply theme background
        self.root.configure(bg=self.theme_manager.get_color("bg"))

    def create_menu(self):
        """Create the menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Table", command=self.create_new_table)
        file_menu.add_separator()
        file_menu.add_command(label="Export Table...", command=self.export_table)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Delete Table", command=self.delete_current_table)
        edit_menu.add_command(label="Clear Table", command=self.clear_current_table)

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Scrape Current Page", command=self.scrape_current_page)

        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        
        # Theme submenu
        theme_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="Theme", menu=theme_menu)
        
        # Add theme options to submenu
        for theme_name in self.theme_manager.get_available_themes():
            display_name = self.theme_manager.get_theme_display_name(theme_name)
            theme_menu.add_command(
                label=display_name, 
                command=lambda t=theme_name: self._select_theme_from_menu(t)
            )

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def create_toolbar(self):
        """Create the modern toolbar"""
        # Main toolbar container
        toolbar_container = ttk.Frame(self.root, style="Card.TFrame")
        toolbar_container.grid(row=1, column=0, sticky="ew", padx=8, pady=(8, 4))

        toolbar = ttk.Frame(toolbar_container)
        toolbar.pack(fill="x", padx=10, pady=8)

        # Left side buttons
        left_frame = ttk.Frame(toolbar)
        left_frame.pack(side=tk.LEFT, fill="y")

        ttk.Button(left_frame, text="📄 New Table", command=self.create_new_table).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="🗑️ Delete Table", command=self.delete_current_table).pack(side=tk.LEFT, padx=2)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=8, fill=tk.Y)

        # Primary action button
        ttk.Button(toolbar, text="🔍 Scrape Data", command=self.scrape_current_page,
                  style="Primary.TButton").pack(side=tk.LEFT, padx=2)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=8, fill=tk.Y)

        ttk.Button(toolbar, text="📊 Export", command=self.export_table).pack(side=tk.LEFT, padx=2)

        # Theme selector dropdown
        theme_frame = ttk.Frame(toolbar)
        theme_frame.pack(side=tk.LEFT, padx=8)
        
        ttk.Label(theme_frame, text="🎨", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Label(theme_frame, text="Theme:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        
        self.theme_var = tk.StringVar()
        self.theme_combo = ttk.Combobox(theme_frame, textvariable=self.theme_var,
                                       state="readonly", width=15)
        self.theme_combo.pack(side=tk.LEFT, padx=2)
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_selected)
        
        # Populate theme dropdown
        self._populate_theme_dropdown()

        # Right side - Table selector
        right_frame = ttk.Frame(toolbar)
        right_frame.pack(side=tk.RIGHT, fill="y")

        ttk.Label(right_frame, text="📋 Current Table:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        self.table_var = tk.StringVar()
        self.table_combo = ttk.Combobox(right_frame, textvariable=self.table_var,
                                       state="readonly", width=18)
        self.table_combo.pack(side=tk.LEFT, padx=2)
        self.table_combo.bind("<<ComboboxSelected>>", self.on_table_selected)

    def create_main_layout(self):
        """Create the modern main layout with browser and data grid"""
        # Main container with padding
        main_container = ttk.Frame(self.root)
        main_container.grid(row=2, column=0, sticky="nsew", padx=8, pady=(4, 8))
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # Main paned window with modern styling
        main_paned = ttk.PanedWindow(main_container, orient=tk.HORIZONTAL)
        main_paned.grid(row=0, column=0, sticky="nsew")

        # Left frame for table list with modern styling
        left_frame = ttk.LabelFrame(main_paned, text="📁 Tables", width=220)
        self.create_table_list(left_frame)
        main_paned.add(left_frame, weight=0)

        # Center paned window for browser and data grid
        center_paned = ttk.PanedWindow(main_paned, orient=tk.VERTICAL)

        # Browser frame with modern styling
        browser_frame = ttk.LabelFrame(center_paned, text="🌐 Amazon Browser")
        self.browser_widget = BrowserWidget(browser_frame, self.theme_manager)
        center_paned.add(browser_frame, weight=1)

        # Data grid frame with modern styling
        data_frame = ttk.LabelFrame(center_paned, text="📊 Scraped Data")
        self.data_grid = DataGrid(data_frame, self.theme_manager)
        center_paned.add(data_frame, weight=1)

        main_paned.add(center_paned, weight=1)

        # Status bar
        self.create_status_bar()

    def create_table_list(self, parent):
        """Create the modern table list widget"""
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        # Container with padding
        list_container = ttk.Frame(parent)
        list_container.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)

        # Listbox with modern theming
        self.table_listbox = self.theme_manager.create_themed_listbox(
            list_container,
            selectmode=tk.SINGLE,
            font=("Segoe UI", 10)
        )
        self.table_listbox.grid(row=0, column=0, sticky="nsew")
        self.table_listbox.bind("<<ListboxSelect>>", self.on_table_list_selected)

        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.table_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table_listbox.config(yscrollcommand=scrollbar.set)

    def create_status_bar(self):
        """Create the modern status bar"""
        # Status bar container with card styling
        status_container = ttk.Frame(self.root, style="Card.TFrame")
        status_container.grid(row=3, column=0, sticky="ew", padx=8, pady=(4, 8))

        status_frame = ttk.Frame(status_container)
        status_frame.pack(fill="x", padx=10, pady=6)

        # Status icon and text
        status_icon = ttk.Label(status_frame, text="✅", font=("Segoe UI", 10))
        status_icon.pack(side=tk.LEFT, padx=(0, 5))

        self.status_var = tk.StringVar()
        self.status_var.set("Ready to scrape Amazon data")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, style="Status.TLabel")
        status_label.pack(side=tk.LEFT, padx=0, pady=0)

        # Progress bar with modern styling
        progress_frame = ttk.Frame(status_frame)
        progress_frame.pack(side=tk.RIGHT, padx=10)

        progress_label = ttk.Label(progress_frame, text="Progress:", style="Status.TLabel")
        progress_label.pack(side=tk.LEFT, padx=(0, 5))

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          mode='determinate', length=150)
        self.progress_bar.pack(side=tk.LEFT)

    def create_new_table(self):
        """Create a new data table"""
        # Simple dialog for table name
        dialog = TableNameDialog(self.root)
        table_name = dialog.result

        if table_name:
            if self.data_manager.create_table(table_name):
                self.update_table_list()
                self.select_table(table_name)
                self.status_var.set(f"Created table: {table_name}")
            else:
                messagebox.showerror("Error", f"Table '{table_name}' already exists")

    def delete_current_table(self):
        """Delete the current table"""
        if not self.current_table:
            messagebox.showwarning("Warning", "No table selected")
            return

        if messagebox.askyesno("Confirm Delete",
                              f"Are you sure you want to delete table '{self.current_table}'?"):
            if self.data_manager.delete_table(self.current_table):
                self.update_table_list()
                self.current_table = None
                self.data_grid.clear_data()
                self.status_var.set("Table deleted")

    def clear_current_table(self):
        """Clear data from current table"""
        if not self.current_table:
            messagebox.showwarning("Warning", "No table selected")
            return

        if messagebox.askyesno("Confirm Clear",
                              f"Are you sure you want to clear all data from '{self.current_table}'?"):
            self.data_manager.clear_table(self.current_table)
            self.data_grid.load_data(self.data_manager.get_table_data(self.current_table))
            self.status_var.set("Table cleared")

    def scrape_current_page(self):
        """Scrape data from the current browser page"""
        if not self.current_table:
            messagebox.showwarning("Warning", "No table selected")
            return

        url = self.browser_widget.get_current_url()
        if not url or "amazon" not in url.lower():
            messagebox.showwarning("Warning", "Please navigate to an Amazon product page")
            return

        # Run scraping in a separate thread to avoid blocking UI
        self.status_var.set("Scraping data...")
        self.progress_var.set(0)

        threading.Thread(target=self._scrape_thread, args=(url,), daemon=True).start()

    def _scrape_thread(self, url):
        """Background thread for scraping"""
        try:
            self.progress_var.set(25)
            data = self.scraper.scrape_product_page(url)

            self.progress_var.set(75)
            if data:
                self.data_manager.add_data(self.current_table, data)
                self.root.after(0, self._update_grid_after_scrape)
                self.root.after(0, lambda: self.status_var.set("Data scraped successfully"))
            else:
                self.root.after(0, lambda: self.status_var.set("No data found"))

        except Exception as e:
            self.root.after(0, lambda: self.status_var.set(f"Scraping failed: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.progress_var.set(0))

    def _update_grid_after_scrape(self):
        """Update the data grid after scraping"""
        data = self.data_manager.get_table_data(self.current_table)
        self.data_grid.load_data(data)

    def export_table(self):
        """Export current table to Excel"""
        if not self.current_table:
            messagebox.showwarning("Warning", "No table selected")
            return

        data = self.data_manager.get_table_data(self.current_table)
        if data.empty:
            messagebox.showwarning("Warning", "No data to export")
            return

        # Show file dialog
        filename = filedialog.asksaveasfilename(
            title="Export Table",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialfile=f"{self.current_table}.xlsx"
        )

        if filename:
            try:
                # Update status
                self.status_var.set("Exporting data...")
                self.root.update()
                
                # Export the data
                success = self.exporter.export_to_excel(data, filename)
                
                if success:
                    self.status_var.set(f"Exported to: {filename}")
                    messagebox.showinfo("Success", f"Data exported successfully to:\n{filename}")
                else:
                    raise Exception("Export returned False")
                    
            except Exception as e:
                error_msg = f"Failed to export: {str(e)}"
                self.status_var.set("Export failed")
                messagebox.showerror("Export Error", error_msg)
                print(f"Export error details: {error_msg}")  # Debug print

    def update_table_list(self):
        """Update the table list and combo box"""
        tables = self.data_manager.get_table_names()

        # Update listbox
        self.table_listbox.delete(0, tk.END)
        for table in tables:
            self.table_listbox.insert(tk.END, table)

        # Update combo box
        self.table_combo['values'] = tables

    def select_table(self, table_name):
        """Select a table and update the UI"""
        self.current_table = table_name
        self.table_var.set(table_name)

        # Update listbox selection
        tables = self.data_manager.get_table_names()
        if table_name in tables:
            index = tables.index(table_name)
            self.table_listbox.selection_clear(0, tk.END)
            self.table_listbox.selection_set(index)

        # Load data into grid
        data = self.data_manager.get_table_data(table_name)
        self.data_grid.load_data(data)

    def on_table_selected(self, event):
        """Handle table selection from combo box"""
        table_name = self.table_var.get()
        if table_name:
            self.select_table(table_name)

    def on_table_list_selected(self, event):
        """Handle table selection from list box"""
        selection = self.table_listbox.curselection()
        if selection:
            table_name = self.table_listbox.get(selection[0])
            self.select_table(table_name)

    def _select_theme_from_menu(self, theme_name):
        """Select theme from menu"""
        if self.theme_manager:
            self.theme_manager.apply_theme(theme_name)
            
            # Update root window background
            self.root.configure(bg=self.theme_manager.get_color("bg"))
            
            # Update table listbox colors
            if hasattr(self, 'table_listbox'):
                self._apply_listbox_theme()
            
            # Apply menu theme
            if self.theme_manager.current_theme == "dark":
                self._apply_dark_menu_theme()
            else:
                self._apply_light_menu_theme()
            
            # Update status
            display_name = self.theme_manager.get_theme_display_name(theme_name)
            self.status_var.set(f"Theme changed to {display_name}")
            
            # Refresh child widgets if needed
            if hasattr(self, 'browser_widget'):
                self.browser_widget.apply_theme()
            if hasattr(self, 'data_grid'):
                self.data_grid.apply_theme()
            
            # Update combobox theme
            self._apply_combobox_theme()
            
            # Update theme combobox theme and selection
            self._apply_theme_combobox_theme()
            self._update_theme_dropdown_selection()

    def _update_theme_dropdown_selection(self):
        """Update the theme dropdown to show current selection"""
        if hasattr(self, 'theme_combo') and self.theme_manager:
            current_display = self.theme_manager.get_theme_display_name(self.theme_manager.current_theme)
            self.theme_var.set(current_display)

    def _apply_combobox_theme(self):
        """Apply theme to combobox widget"""
        if self.theme_manager and hasattr(self, 'table_combo'):
            theme = self.theme_manager.themes[self.theme_manager.current_theme]
            try:
                # Apply theme directly to the combobox widget (same approach as search entry)
                self.table_combo.configure(
                    fieldbackground=theme["entry_bg"],
                    background=theme["entry_bg"],
                    foreground=theme["entry_fg"],
                    bordercolor=theme["entry_border"],
                    arrowcolor=theme["primary"]
                )
            except tk.TclError as e:
                print(f"Combobox theme error: {e}")
                pass

    def _populate_theme_dropdown(self):
        """Populate the theme dropdown with available themes"""
        if self.theme_manager and hasattr(self, 'theme_combo'):
            themes = self.theme_manager.get_available_themes()
            display_names = [self.theme_manager.get_theme_display_name(theme) for theme in themes]
            self.theme_combo['values'] = display_names
            
            # Set current theme as selected
            current_display = self.theme_manager.get_theme_display_name(self.theme_manager.current_theme)
            self.theme_var.set(current_display)

    def on_theme_selected(self, event=None):
        """Handle theme selection from dropdown"""
        if self.theme_manager and hasattr(self, 'theme_combo'):
            selected_display = self.theme_var.get()
            
            # Find the theme name from display name
            for theme_name in self.theme_manager.get_available_themes():
                if self.theme_manager.get_theme_display_name(theme_name) == selected_display:
                    self.theme_manager.apply_theme(theme_name)
                    
                    # Update root window background
                    self.root.configure(bg=self.theme_manager.get_color("bg"))
                    
                    # Update table listbox colors
                    if hasattr(self, 'table_listbox'):
                        self._apply_listbox_theme()
                    
                    # Apply menu theme
                    if self.theme_manager.current_theme == "dark":
                        self._apply_dark_menu_theme()
                    else:
                        self._apply_light_menu_theme()
                    
                    # Update status
                    self.status_var.set(f"Theme changed to {selected_display}")
                    
                    # Refresh child widgets if needed
                    if hasattr(self, 'browser_widget'):
                        self.browser_widget.apply_theme()
                    if hasattr(self, 'data_grid'):
                        self.data_grid.apply_theme()
                    
                    # Update combobox theme
                    self._apply_combobox_theme()
                    
                    # Update theme combobox theme
                    self._apply_theme_combobox_theme()
                    break

    def _apply_theme_combobox_theme(self):
        """Apply theme to theme combobox widget"""
        if self.theme_manager and hasattr(self, 'theme_combo'):
            theme = self.theme_manager.themes[self.theme_manager.current_theme]
            try:
                # Apply theme directly to the theme combobox widget
                self.theme_combo.configure(
                    fieldbackground=theme["entry_bg"],
                    background=theme["entry_bg"],
                    foreground=theme["entry_fg"],
                    bordercolor=theme["entry_border"],
                    arrowcolor=theme["primary"]
                )
            except tk.TclError as e:
                print(f"Theme combobox theme error: {e}")
                pass

    def _apply_dark_menu_theme(self):
        """Apply dark theme to menu bar"""
        theme = self.theme_manager.themes["dark"]
        try:
            # Configure menu colors
            menubar = self.root.nametowidget(".!menu")
            menubar.configure(
                bg=theme["panel_bg"],
                fg=theme["fg"],
                activebackground=theme["button_hover"],
                activeforeground=theme["fg"],
                selectcolor=theme["primary"]
            )
        except:
            pass

    def _apply_light_menu_theme(self):
        """Apply light theme to menu bar"""
        theme = self.theme_manager.themes["bright"]
        try:
            # Configure menu colors
            menubar = self.root.nametowidget(".!menu")
            menubar.configure(
                bg=theme["panel_bg"],
                fg=theme["fg"],
                activebackground=theme["button_hover"],
                activeforeground=theme["fg"],
                selectcolor=theme["primary"]
            )
        except:
            pass

    def update_status(self, message: str, status_type: str = "info"):
        """Update status with color coding"""
        # Update icon based on status type
        icons = {
            'success': '✅',
            'warning': '⚠️',
            'error': '❌',
            'info': 'ℹ️',
            'loading': '⏳'
        }

        # Find and update status icon
        for child in self.root.winfo_children():
            if isinstance(child, ttk.Frame):
                for grandchild in child.winfo_children():
                    if isinstance(grandchild, ttk.Frame):
                        for widget in grandchild.winfo_children():
                            if isinstance(widget, ttk.Label) and widget.cget('text') in icons.values():
                                widget.configure(text=icons.get(status_type, 'ℹ️'))
                                break

        self.status_var.set(message)

    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About Amazon Web Scraper",
                           "✨ Amazon Web Scraper v2.0\n\n"
                           "A modern desktop application for scraping Amazon product data\n"
                           "with beautiful themes and Excel-style data management.\n\n"
                           "Features:\n"
                           "• Modern bright theme system\n"
                           "• Excel-style data grid\n"
                           "• Integrated Amazon browser\n"
                           "• Advanced export capabilities")

    def _add_test_data(self):
        """Add some test data to demonstrate export functionality"""
        if self.current_table:
            test_data = {
                'url': 'https://www.amazon.com/dp/B08N5WRWNW',
                'title': 'Amazon Echo Dot (4th Gen)',
                'price': '$49.99',
                'rating': '4.5',
                'review_count': '125000',
                'availability': 'In Stock',
                'brand': 'Amazon',
                'description': 'Smart speaker with Alexa',
                'features': 'Voice control, Music streaming, Smart home hub',
                'image_url': 'https://example.com/image.jpg',
                'category': 'Electronics',
                'asin': 'B08N5WRWNW',
                'scraped_at': '2024-01-15 10:30:00',
                'scraping_success': True
            }
            
            # Add test data to current table
            self.data_manager.add_data(self.current_table, test_data)
            
            # Update the data grid
            data = self.data_manager.get_table_data(self.current_table)
            self.data_grid.load_data(data)


class TableNameDialog:
    def __init__(self, parent):
        self.result = None

        # Create modern dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("📄 New Table")
        self.dialog.geometry("400x160")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Apply theme background
        if hasattr(parent, 'theme_manager'):
            theme = parent.theme_manager.themes[parent.theme_manager.current_theme]
            theme_bg = theme["bg"]
            panel_bg = theme["panel_bg"]
            fg_color = theme["fg"]
            entry_bg = theme["entry_bg"]
            entry_fg = theme["entry_fg"]
        else:
            theme_bg = "#fafafa"
            panel_bg = "#ffffff"
            fg_color = "#2c3e50"
            entry_bg = "#ffffff"
            entry_fg = "#2c3e50"

        self.dialog.configure(bg=theme_bg)

        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 100, parent.winfo_rooty() + 100))

        # Create modern styled widgets
        main_frame = ttk.Frame(self.dialog, style="Card.TFrame")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Header with icon
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(header_frame, text="📋", font=("Segoe UI", 14)).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Label(header_frame, text="Create New Table",
                 style="Title.TLabel").pack(side=tk.LEFT)

        # Entry field
        entry_frame = ttk.Frame(main_frame)
        entry_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(entry_frame, text="Table Name:", style="Heading.TLabel").pack(anchor="w", pady=(0, 5))
        self.entry = ttk.Entry(entry_frame, width=35, font=("Segoe UI", 10))
        self.entry.pack(fill="x")
        self.entry.focus()
        
        # Apply theme colors to entry if available
        if hasattr(parent, 'theme_manager'):
            theme = parent.theme_manager.themes[parent.theme_manager.current_theme]
            try:
                self.entry.configure(
                    fieldbackground=theme["entry_bg"],
                    background=theme["entry_bg"],
                    foreground=theme["entry_fg"],
                    insertcolor=theme["fg"]
                )
            except tk.TclError:
                pass

        # Modern button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")

        # Right-aligned buttons
        btn_container = ttk.Frame(button_frame)
        btn_container.pack(side=tk.RIGHT)

        ttk.Button(btn_container, text="❌ Cancel", command=self.cancel_clicked).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="✅ Create Table", command=self.ok_clicked,
                  style="Primary.TButton").pack(side=tk.LEFT, padx=5)

        # Bind Enter key
        self.entry.bind('<Return>', lambda e: self.ok_clicked())

        # Wait for dialog to close
        self.dialog.wait_window()

    def ok_clicked(self):
        name = self.entry.get().strip()
        if name:
            self.result = name
            self.dialog.destroy()

    def cancel_clicked(self):
        self.dialog.destroy()