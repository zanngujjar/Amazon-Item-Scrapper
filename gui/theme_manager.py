"""
Theme Manager for Amazon Web Scraper
Handles bright, modern themes and consistent styling
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any


class ThemeManager:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.current_theme = "bright"
        self.themes = self._define_themes()
        self.style = ttk.Style()

        # Apply initial theme
        self.apply_theme(self.current_theme)

    def _define_themes(self) -> Dict[str, Dict[str, Any]]:
        """Define bright, modern themes"""
        return {
            "bright": {
                # Main colors
                "bg": "#fafafa",
                "fg": "#2c3e50",
                "panel_bg": "#ffffff",
                "header_bg": "#f8f9fa",

                # Accent colors
                "primary": "#3498db",
                "primary_hover": "#2980b9",
                "success": "#27ae60",
                "warning": "#f39c12",
                "error": "#e74c3c",

                # Interactive elements
                "button_bg": "#ecf0f1",
                "button_fg": "#2c3e50",
                "button_hover": "#d5dbdb",
                "button_active": "#bdc3c7",

                # Entry and input fields
                "entry_bg": "#ffffff",
                "entry_fg": "#2c3e50",
                "entry_border": "#bdc3c7",
                "entry_focus": "#3498db",

                # Grid and table
                "grid_bg": "#ffffff",
                "grid_alt": "#f8f9fa",
                "grid_select": "#3498db",
                "grid_select_fg": "#ffffff",
                "grid_border": "#ecf0f1",
                "grid_header": "#e9ecef",

                # Status and feedback
                "status_bg": "#f1f2f6",
                "border": "#dee2e6",
                "shadow": "#00000010",

                # Special elements
                "accent_light": "#ebf3fd",
                "accent_border": "#3498db",
            },

            "light_blue": {
                # Main colors
                "bg": "#f0f8ff",
                "fg": "#1a365d",
                "panel_bg": "#ffffff",
                "header_bg": "#e6f3ff",

                # Accent colors
                "primary": "#2563eb",
                "primary_hover": "#1d4ed8",
                "success": "#059669",
                "warning": "#d97706",
                "error": "#dc2626",

                # Interactive elements
                "button_bg": "#dbeafe",
                "button_fg": "#1e40af",
                "button_hover": "#bfdbfe",
                "button_active": "#93c5fd",

                # Entry and input fields
                "entry_bg": "#ffffff",
                "entry_fg": "#1a365d",
                "entry_border": "#93c5fd",
                "entry_focus": "#2563eb",

                # Grid and table
                "grid_bg": "#ffffff",
                "grid_alt": "#f0f8ff",
                "grid_select": "#2563eb",
                "grid_select_fg": "#ffffff",
                "grid_border": "#dbeafe",
                "grid_header": "#e0f2fe",

                # Status and feedback
                "status_bg": "#f0f9ff",
                "border": "#bfdbfe",
                "shadow": "#00000015",

                # Special elements
                "accent_light": "#eff6ff",
                "accent_border": "#2563eb",
            },

            "dark": {
                # Main colors
                "bg": "#1a1a1a",
                "fg": "#e5e5e5",
                "panel_bg": "#2d2d2d",
                "header_bg": "#363636",

                # Accent colors
                "primary": "#4a9eff",
                "primary_hover": "#6bb3ff",
                "success": "#4ade80",
                "warning": "#facc15",
                "error": "#f87171",

                # Interactive elements
                "button_bg": "#404040",
                "button_fg": "#e5e5e5",
                "button_hover": "#525252",
                "button_active": "#737373",

                # Entry and input fields
                "entry_bg": "#333333",
                "entry_fg": "#e5e5e5",
                "entry_border": "#525252",
                "entry_focus": "#4a9eff",

                # Grid and table
                "grid_bg": "#2d2d2d",
                "grid_alt": "#363636",
                "grid_select": "#4a9eff",
                "grid_select_fg": "#ffffff",
                "grid_border": "#404040",
                "grid_header": "#404040",

                # Status and feedback
                "status_bg": "#262626",
                "border": "#525252",
                "shadow": "#00000030",

                # Special elements
                "accent_light": "#1e3a5f",
                "accent_border": "#4a9eff",
            },

            "purple": {
                # Main colors
                "bg": "#f8f4ff",
                "fg": "#4a1a4a",
                "panel_bg": "#ffffff",
                "header_bg": "#f0e6ff",

                # Accent colors
                "primary": "#8b5cf6",
                "primary_hover": "#7c3aed",
                "success": "#10b981",
                "warning": "#f59e0b",
                "error": "#ef4444",

                # Interactive elements
                "button_bg": "#ede9fe",
                "button_fg": "#6d28d9",
                "button_hover": "#ddd6fe",
                "button_active": "#c4b5fd",

                # Entry and input fields
                "entry_bg": "#ffffff",
                "entry_fg": "#4a1a4a",
                "entry_border": "#c4b5fd",
                "entry_focus": "#8b5cf6",

                # Grid and table
                "grid_bg": "#ffffff",
                "grid_alt": "#f8f4ff",
                "grid_select": "#8b5cf6",
                "grid_select_fg": "#ffffff",
                "grid_border": "#e0e7ff",
                "grid_header": "#f0e6ff",

                # Status and feedback
                "status_bg": "#f3f0ff",
                "border": "#c4b5fd",
                "shadow": "#00000015",

                # Special elements
                "accent_light": "#f0e6ff",
                "accent_border": "#8b5cf6",
            },

            "green": {
                # Main colors
                "bg": "#f0fdf4",
                "fg": "#14532d",
                "panel_bg": "#ffffff",
                "header_bg": "#dcfce7",

                # Accent colors
                "primary": "#22c55e",
                "primary_hover": "#16a34a",
                "success": "#059669",
                "warning": "#d97706",
                "error": "#dc2626",

                # Interactive elements
                "button_bg": "#dcfce7",
                "button_fg": "#15803d",
                "button_hover": "#bbf7d0",
                "button_active": "#86efac",

                # Entry and input fields
                "entry_bg": "#ffffff",
                "entry_fg": "#14532d",
                "entry_border": "#86efac",
                "entry_focus": "#22c55e",

                # Grid and table
                "grid_bg": "#ffffff",
                "grid_alt": "#f0fdf4",
                "grid_select": "#22c55e",
                "grid_select_fg": "#ffffff",
                "grid_border": "#dcfce7",
                "grid_header": "#dcfce7",

                # Status and feedback
                "status_bg": "#f0fdf4",
                "border": "#86efac",
                "shadow": "#00000015",

                # Special elements
                "accent_light": "#dcfce7",
                "accent_border": "#22c55e",
            },

            "orange": {
                # Main colors
                "bg": "#fff7ed",
                "fg": "#9a3412",
                "panel_bg": "#ffffff",
                "header_bg": "#fed7aa",

                # Accent colors
                "primary": "#f97316",
                "primary_hover": "#ea580c",
                "success": "#059669",
                "warning": "#d97706",
                "error": "#dc2626",

                # Interactive elements
                "button_bg": "#fed7aa",
                "button_fg": "#c2410c",
                "button_hover": "#fdba74",
                "button_active": "#fb923c",

                # Entry and input fields
                "entry_bg": "#ffffff",
                "entry_fg": "#9a3412",
                "entry_border": "#fb923c",
                "entry_focus": "#f97316",

                # Grid and table
                "grid_bg": "#ffffff",
                "grid_alt": "#fff7ed",
                "grid_select": "#f97316",
                "grid_select_fg": "#ffffff",
                "grid_border": "#fed7aa",
                "grid_header": "#fed7aa",

                # Status and feedback
                "status_bg": "#fff7ed",
                "border": "#fb923c",
                "shadow": "#00000015",

                # Special elements
                "accent_light": "#fed7aa",
                "accent_border": "#f97316",
            },

            "dark_purple": {
                # Main colors
                "bg": "#1a0d1a",
                "fg": "#e5d5e5",
                "panel_bg": "#2d1a2d",
                "header_bg": "#3d1a3d",

                # Accent colors
                "primary": "#a855f7",
                "primary_hover": "#9333ea",
                "success": "#4ade80",
                "warning": "#facc15",
                "error": "#f87171",

                # Interactive elements
                "button_bg": "#3d1a3d",
                "button_fg": "#e5d5e5",
                "button_hover": "#4d1a4d",
                "button_active": "#5d1a5d",

                # Entry and input fields
                "entry_bg": "#2d1a2d",
                "entry_fg": "#e5d5e5",
                "entry_border": "#4d1a4d",
                "entry_focus": "#a855f7",

                # Grid and table
                "grid_bg": "#2d1a2d",
                "grid_alt": "#3d1a3d",
                "grid_select": "#a855f7",
                "grid_select_fg": "#ffffff",
                "grid_border": "#3d1a3d",
                "grid_header": "#3d1a3d",

                # Status and feedback
                "status_bg": "#1a0d1a",
                "border": "#4d1a4d",
                "shadow": "#00000030",

                # Special elements
                "accent_light": "#2d1a2d",
                "accent_border": "#a855f7",
            }
        }

    def apply_theme(self, theme_name: str = None):
        """Apply theme to the application"""
        if theme_name and theme_name in self.themes:
            self.current_theme = theme_name

        theme = self.themes[self.current_theme]

        # Configure root window
        self.root.configure(bg=theme["bg"])

        # Apply TTK styles
        self._configure_styles(theme)

        # Update text widgets
        self.update_text_widgets()
        
        # Force TTK style refresh
        self._refresh_ttk_styles()

    def _configure_styles(self, theme: Dict[str, str]):
        """Configure TTK widget styles with bright theme"""

        # Configure general frame styles
        self.style.configure("TFrame",
                           background=theme["bg"],
                           relief="flat")

        self.style.configure("Card.TFrame",
                           background=theme["panel_bg"],
                           relief="flat",
                           borderwidth=1)

        # Configure label styles
        self.style.configure("TLabel",
                           background=theme["bg"],
                           foreground=theme["fg"],
                           font=("Segoe UI", 9))

        self.style.configure("Heading.TLabel",
                           background=theme["header_bg"],
                           foreground=theme["fg"],
                           font=("Segoe UI", 10, "bold"))

        self.style.configure("Title.TLabel",
                           background=theme["bg"],
                           foreground=theme["primary"],
                           font=("Segoe UI", 12, "bold"))

        # Configure button styles with light blue outline
        self.style.configure("TButton",
                           background=theme["panel_bg"],
                           foreground=theme["primary"],
                           borderwidth=2,
                           relief="solid",
                           bordercolor=theme["primary"],
                           padding=(8, 4),
                           font=("Segoe UI", 9, "bold"))

        self.style.map("TButton",
                      background=[("active", theme["accent_light"]),
                                ("pressed", theme["accent_light"])],
                      bordercolor=[("active", theme["primary_hover"]),
                                 ("pressed", theme["primary_hover"])],
                      foreground=[("active", theme["primary_hover"]),
                                ("pressed", theme["primary_hover"])])

        # Primary button style - filled
        self.style.configure("Primary.TButton",
                           background=theme["bg"],
                           foreground=theme["primary"],
                           borderwidth=2,
                           bordercolor=theme["primary"],
                           relief="solid",
                           padding=(12, 6),
                           font=("Segoe UI", 9, "bold"))

        self.style.map("Primary.TButton",
                      background=[("active", theme["primary_hover"]),
                                ("pressed", theme["primary_hover"])],
                      bordercolor=[("active", theme["primary_hover"]),
                                 ("pressed", theme["primary_hover"])])

        # Success button style - filled
        self.style.configure("Success.TButton",
                           background=theme["bg"],
                           foreground=theme["primary"],
                           borderwidth=2,
                           bordercolor=theme["primary"],
                           relief="solid",
                           padding=(8, 4),
                           font=("Segoe UI", 9, "bold"))

        # Configure entry styles
        self.style.configure("TEntry",
                           fieldbackground=theme["entry_bg"],
                           background=theme["entry_bg"],
                           foreground=theme["entry_fg"],
                           bordercolor=theme["entry_border"],
                           lightcolor=theme["entry_border"],
                           darkcolor=theme["entry_border"],
                           borderwidth=1,
                           insertcolor=theme["fg"],
                           padding=(4, 4),
                           font=("Segoe UI", 9))

        self.style.map("TEntry",
                      focuscolor=[("focus", theme["entry_focus"])],
                      bordercolor=[("focus", theme["entry_focus"])])

        # Configure combobox - removed to prevent overriding direct widget configuration
        # Combobox styling is now handled directly on the widget in main_window.py

        # Configure treeview (data grid)
        self.style.configure("Treeview",
                           background=theme["grid_bg"],
                           foreground=theme["fg"],
                           fieldbackground=theme["grid_bg"],
                           bordercolor=theme["grid_border"],
                           borderwidth=0,
                           font=("Segoe UI", 9))

        self.style.configure("Treeview.Heading",
                           background=theme["grid_header"],
                           foreground=theme["fg"],
                           borderwidth=1,
                           relief="flat",
                           font=("Segoe UI", 9, "bold"))

        self.style.map("Treeview",
                      background=[("selected", theme["grid_select"])],
                      foreground=[("selected", theme["grid_select_fg"])])

        self.style.map("Treeview.Heading",
                      background=[("active", theme["button_hover"])])

        # Configure alternative row colors for treeview
        self.style.configure("Treeview",
                           background=theme["grid_bg"],
                           foreground=theme["fg"])

        # Configure treeview tags for alternating row colors
        self.style.map("Treeview",
                      background=[("selected", theme["grid_select"]),
                                ("!selected", theme["grid_bg"])],
                      foreground=[("selected", theme["grid_select_fg"]),
                                ("!selected", theme["fg"])])

        # Configure progressbar
        self.style.configure("TProgressbar",
                           background=theme["primary"],
                           troughcolor=theme["accent_light"],
                           bordercolor=theme["border"],
                           lightcolor=theme["primary"],
                           darkcolor=theme["primary"],
                           borderwidth=0)

        # Configure labelframes
        self.style.configure("TLabelframe",
                           background=theme["bg"],
                           foreground=theme["fg"],
                           bordercolor=theme["border"],
                           borderwidth=1,
                           relief="solid")

        self.style.configure("TLabelframe.Label",
                           background=theme["bg"],
                           foreground=theme["primary"],
                           font=("Segoe UI", 9, "bold"))

        # Configure separators
        self.style.configure("TSeparator",
                           background=theme["border"])

        # Configure status label style
        self.style.configure("Status.TLabel",
                           background=theme["status_bg"],
                           foreground=theme["fg"],
                           font=("Segoe UI", 9))

        # Configure scrollbars
        self.style.configure("TScrollbar",
                           background=theme["button_bg"],
                           troughcolor=theme["accent_light"],
                           bordercolor=theme["border"],
                           arrowcolor=theme["primary"],
                           darkcolor=theme["button_bg"],
                           lightcolor=theme["button_bg"])

        self.style.map("TScrollbar",
                      background=[("active", theme["button_hover"])])

    def _refresh_ttk_styles(self):
        """Force refresh of all TTK widgets to apply new styles"""
        try:
            # Force style refresh by updating the theme
            self.style.theme_use('clam')  # Reset to default theme
            self.style.theme_use('clam')  # Apply again to force refresh
            
            # Alternative method: force update all widgets
            for widget in self.root.winfo_children():
                self._refresh_widget_styles(widget)
        except Exception as e:
            # Silently handle any errors
            pass

    def _refresh_widget_styles(self, widget):
        """Recursively refresh widget styles"""
        try:
            # Force widget to update its style
            if hasattr(widget, 'configure'):
                widget.configure()
            
            # Recursively update children
            for child in widget.winfo_children():
                self._refresh_widget_styles(child)
        except:
            pass

    def get_color(self, color_name: str) -> str:
        """Get color value from current theme"""
        return self.themes[self.current_theme].get(color_name, "#000000")

    def create_themed_text(self, parent, **kwargs):
        """Create a text widget with theme colors"""
        theme = self.themes[self.current_theme]

        defaults = {
            'bg': theme["entry_bg"],
            'fg': theme["entry_fg"],
            'selectbackground': theme["grid_select"],
            'selectforeground': theme["grid_select_fg"],
            'insertbackground': theme["fg"],
            'relief': 'solid',
            'borderwidth': 1,
            'font': ("Segoe UI", 9),
            'wrap': tk.WORD,
            'padx': 8,
            'pady': 8
        }

        defaults.update(kwargs)
        text_widget = tk.Text(parent, **defaults)

        # Store reference for theme updates
        if not hasattr(self, '_text_widgets'):
            self._text_widgets = []
        self._text_widgets.append(text_widget)

        return text_widget

    def update_text_widgets(self):
        """Update all tracked text widgets with current theme"""
        if not hasattr(self, '_text_widgets'):
            return

        theme = self.themes[self.current_theme]

        # Remove dead widget references
        self._text_widgets = [w for w in self._text_widgets if w.winfo_exists()]

        for widget in self._text_widgets:
            try:
                widget.configure(
                    bg=theme["entry_bg"],
                    fg=theme["entry_fg"],
                    selectbackground=theme["grid_select"],
                    selectforeground=theme["grid_select_fg"],
                    insertbackground=theme["fg"]
                )
            except tk.TclError:
                # Widget no longer exists
                pass

        # Update tracked listbox widgets
        if hasattr(self, '_listbox_widgets'):
            self._listbox_widgets = [w for w in self._listbox_widgets if w.winfo_exists()]

            for widget in self._listbox_widgets:
                try:
                    widget.configure(
                        bg=theme["entry_bg"],
                        fg=theme["entry_fg"],
                        selectbackground=theme["grid_select"],
                        selectforeground=theme["grid_select_fg"]
                    )
                except tk.TclError:
                    pass

    def create_themed_listbox(self, parent, **kwargs):
        """Create a listbox widget with theme colors"""
        theme = self.themes[self.current_theme]

        defaults = {
            'bg': theme["entry_bg"],
            'fg': theme["entry_fg"],
            'selectbackground': theme["grid_select"],
            'selectforeground': theme["grid_select_fg"],
            'relief': 'solid',
            'borderwidth': 1,
            'font': ("Segoe UI", 9),
            'highlightthickness': 0
        }

        defaults.update(kwargs)
        listbox_widget = tk.Listbox(parent, **defaults)

        # Store reference for theme updates
        if not hasattr(self, '_listbox_widgets'):
            self._listbox_widgets = []
        self._listbox_widgets.append(listbox_widget)

        return listbox_widget

    def get_status_color(self, status_type: str) -> str:
        """Get color for status messages"""
        theme = self.themes[self.current_theme]
        status_colors = {
            'success': theme["success"],
            'warning': theme["warning"],
            'error': theme["error"],
            'info': theme["primary"],
            'default': theme["fg"]
        }
        return status_colors.get(status_type, status_colors['default'])

    def toggle_theme(self):
        """Cycle through all available themes"""
        theme_names = list(self.themes.keys())
        current_index = theme_names.index(self.current_theme)
        next_index = (current_index + 1) % len(theme_names)
        next_theme = theme_names[next_index]
        
        self.apply_theme(next_theme)
        return next_theme
    
    def get_available_themes(self):
        """Get list of available theme names"""
        return list(self.themes.keys())
    
    def get_theme_display_name(self, theme_name):
        """Get display name for theme"""
        display_names = {
            "bright": "☀️ Bright",
            "light_blue": "💙 Light Blue", 
            "dark": "🌙 Dark",
            "purple": "💜 Purple",
            "green": "💚 Green",
            "orange": "🧡 Orange",
            "dark_purple": "🖤 Dark Purple"
        }
        return display_names.get(theme_name, theme_name.title())

    def force_update_entry_widgets(self):
        """Force update all TTK Entry widgets with current theme"""
        theme = self.themes[self.current_theme]
        try:
            # Update TEntry style
            self.style.configure("TEntry",
                               fieldbackground=theme["entry_bg"],
                               background=theme["entry_bg"],
                               foreground=theme["entry_fg"],
                               bordercolor=theme["entry_border"],
                               lightcolor=theme["entry_border"],
                               darkcolor=theme["entry_border"],
                               borderwidth=1,
                               insertcolor=theme["fg"],
                               padding=(4, 4),
                               font=("Segoe UI", 9))

            self.style.map("TEntry",
                          focuscolor=[("focus", theme["entry_focus"])],
                          bordercolor=[("focus", theme["entry_focus"])])
            
            # Force style refresh
            self.style.theme_use('clam')
        except Exception as e:
            pass

    def force_update_combobox_widgets(self):
        """Force update all TTK Combobox widgets with current theme"""
        # This method is no longer needed since combobox styling is handled directly on widgets
        pass