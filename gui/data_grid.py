"""
Excel-style Data Grid for Amazon Web Scraper
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd


class DataGrid:
    def __init__(self, parent, theme_manager=None):
        self.parent = parent
        self.theme_manager = theme_manager
        self.data = pd.DataFrame()

        self.setup_ui()

    def setup_ui(self):
        """Setup the modern data grid UI"""
        self.parent.grid_rowconfigure(1, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)

        # Modern toolbar with better styling
        toolbar_container = ttk.Frame(self.parent, style="Card.TFrame")
        toolbar_container.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))

        toolbar = ttk.Frame(toolbar_container)
        toolbar.pack(fill="x", padx=10, pady=6)

        # Left side - Row count and actions
        left_frame = ttk.Frame(toolbar)
        left_frame.pack(side=tk.LEFT, fill="y")

        # Row count with icon
        count_frame = ttk.Frame(left_frame)
        count_frame.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(count_frame, text="📊", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Label(count_frame, text="Rows:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 3))
        self.row_count_var = tk.StringVar()
        self.row_count_var.set("0")
        ttk.Label(count_frame, textvariable=self.row_count_var, style="Heading.TLabel").pack(side=tk.LEFT)

        # Action buttons
        ttk.Button(left_frame, text="🗑️ Clear All", command=self.clear_data).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="❌ Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=2)

        # Right side - Search functionality
        search_frame = ttk.Frame(toolbar)
        search_frame.pack(side=tk.RIGHT, fill="y")

        ttk.Label(search_frame, text="🔍", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Label(search_frame, text="Search:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=2)
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        # Apply initial theme to search entry
        if self.theme_manager:
            self.theme_manager.force_update_entry_widgets()
            self._apply_search_entry_theme()

        # Main treeview frame with modern styling
        tree_container = ttk.Frame(self.parent, style="Card.TFrame")
        tree_container.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        tree_frame = ttk.Frame(tree_container)
        tree_frame.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        # Create modern treeview
        self.tree = ttk.Treeview(tree_frame, show="tree headings", height=15)
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        # Apply initial theme to treeview
        if self.theme_manager:
            self._apply_treeview_theme()

        # Modern scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=v_scrollbar.set)

        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        self.tree.configure(xscrollcommand=h_scrollbar.set)

        # Bind double-click for editing
        self.tree.bind("<Double-1>", self.on_double_click)

        # Context menu
        self.setup_context_menu()

    def setup_context_menu(self):
        """Setup modern context menu for the treeview"""
        self.context_menu = tk.Menu(self.parent, tearoff=0, font=("Segoe UI", 9))
        self.context_menu.add_command(label="📋 Copy", command=self.copy_selected)
        self.context_menu.add_command(label="❌ Delete Row", command=self.delete_selected)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="👁️ View Details", command=self.view_details)

        self.tree.bind("<Button-3>", self.show_context_menu)

    def show_context_menu(self, event):
        """Show context menu"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        except:
            pass
        finally:
            self.context_menu.grab_release()

    def load_data(self, dataframe):
        """Load data from a pandas DataFrame"""
        self.data = dataframe.copy()
        self.refresh_display()

    def refresh_display(self):
        """Refresh the treeview display"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)

        if self.data.empty:
            self.tree["columns"] = ()
            self.tree["show"] = "tree"
            self.row_count_var.set("0")
            return

        # Setup columns
        columns = list(self.data.columns)
        self.tree["columns"] = columns
        self.tree["show"] = "tree headings"

        # Configure column widths and headings
        self.tree.column("#0", width=50, minwidth=50, anchor=tk.CENTER)
        self.tree.heading("#0", text="#", anchor=tk.CENTER)

        for col in columns:
            self.tree.column(col, width=150, minwidth=100, anchor=tk.W)
            self.tree.heading(col, text=col, anchor=tk.W,
                            command=lambda c=col: self.sort_by_column(c))

        # Insert data
        for index, row in self.data.iterrows():
            values = []
            for col in columns:
                value = row[col]
                # Format the value for display
                if pd.isna(value):
                    values.append("")
                elif isinstance(value, float):
                    values.append(f"{value:.2f}")
                else:
                    values.append(str(value))

            self.tree.insert("", tk.END, text=str(index + 1), values=values)

        self.row_count_var.set(str(len(self.data)))

    def sort_by_column(self, column):
        """Sort data by the specified column"""
        if column in self.data.columns:
            # Toggle sort order
            if hasattr(self, '_sort_reverse') and hasattr(self, '_sort_column'):
                if self._sort_column == column:
                    self._sort_reverse = not self._sort_reverse
                else:
                    self._sort_reverse = False
            else:
                self._sort_reverse = False

            self._sort_column = column

            # Sort the data
            self.data = self.data.sort_values(by=column, ascending=not self._sort_reverse)
            self.refresh_display()

    def on_search(self, event=None):
        """Filter data based on search term"""
        search_term = self.search_var.get().lower()

        if not search_term:
            self.refresh_display()
            return

        # Filter data containing search term in any column
        mask = self.data.astype(str).apply(lambda x: x.str.lower().str.contains(search_term, na=False)).any(axis=1)
        filtered_data = self.data[mask]

        # Temporarily store original data
        original_data = self.data
        self.data = filtered_data
        self.refresh_display()
        self.data = original_data  # Restore original data

    def on_double_click(self, event):
        """Handle double-click for cell editing"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return

        # Get the column clicked
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return

        column = self.tree.identify_column(event.x, event.y)
        if column == "#0":  # Row number column
            return

        # Get column name
        col_index = int(column[1:]) - 1  # Remove '#' and convert to 0-based index
        if col_index >= len(self.data.columns):
            return

        col_name = self.data.columns[col_index]

        # Get current value
        row_id = int(self.tree.item(item)["text"]) - 1  # Convert to 0-based index
        current_value = self.data.iloc[row_id, col_index]

        # Create edit dialog
        self.edit_cell(row_id, col_name, current_value)

    def edit_cell(self, row_index, column_name, current_value):
        """Show edit dialog for a cell"""
        dialog = CellEditDialog(self.parent, column_name, current_value)
        new_value = dialog.result

        if new_value is not None:
            # Update the data
            self.data.iloc[row_index, self.data.columns.get_loc(column_name)] = new_value
            self.refresh_display()

    def copy_selected(self):
        """Copy selected cells to clipboard"""
        selection = self.tree.selection()
        if not selection:
            return

        # Get selected data
        copied_data = []
        for item in selection:
            row_values = self.tree.item(item)["values"]
            copied_data.append("\t".join(str(v) for v in row_values))

        clipboard_text = "\n".join(copied_data)
        self.parent.clipboard_clear()
        self.parent.clipboard_append(clipboard_text)

    def delete_selected(self):
        """Delete selected rows"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "No rows selected")
            return

        if messagebox.askyesno("Confirm Delete", f"Delete {len(selection)} row(s)?"):
            # Get row indices to delete
            indices_to_delete = []
            for item in selection:
                row_num = int(self.tree.item(item)["text"]) - 1
                indices_to_delete.append(row_num)

            # Delete from dataframe
            self.data = self.data.drop(self.data.index[indices_to_delete]).reset_index(drop=True)
            self.refresh_display()

    def clear_data(self):
        """Clear all data"""
        if self.data.empty:
            return

        if messagebox.askyesno("Confirm Clear", "Clear all data?"):
            self.data = pd.DataFrame()
            self.refresh_display()

    def view_details(self):
        """View details of selected row"""
        selection = self.tree.selection()
        if not selection:
            return

        item = selection[0]
        row_num = int(self.tree.item(item)["text"]) - 1
        row_data = self.data.iloc[row_num]

        # Create details dialog
        DetailsDialog(self.parent, row_data)

    def _apply_search_entry_theme(self):
        """Apply theme to search entry widget"""
        if self.theme_manager:
            theme = self.theme_manager.themes[self.theme_manager.current_theme]
            try:
                self.search_entry.configure(
                    fieldbackground=theme["entry_bg"],
                    background=theme["entry_bg"],
                    foreground=theme["entry_fg"],
                    insertcolor=theme["fg"]
                )
            except tk.TclError:
                pass

    def _apply_treeview_theme(self):
        """Apply theme to treeview widget"""
        if self.theme_manager:
            theme = self.theme_manager.themes[self.theme_manager.current_theme]
            try:
                self.tree.configure(
                    bg=theme["grid_bg"],
                    fg=theme["fg"],
                    selectbackground=theme["grid_select"],
                    selectforeground=theme["grid_select_fg"]
                )
            except tk.TclError:
                pass

    def apply_theme(self):
        """Apply theme changes to the data grid"""
        if self.theme_manager:
            theme = self.theme_manager.themes[self.theme_manager.current_theme]
            
            # Force update TTK entry widgets
            self.theme_manager.force_update_entry_widgets()
            
            # Update treeview colors
            self._apply_treeview_theme()

            # Update search entry colors
            self._apply_search_entry_theme()

            # Refresh the treeview to pick up new theme colors
            self.refresh_display()

            # Update any context menu colors
            if hasattr(self, 'context_menu'):
                try:
                    self.context_menu.configure(
                        bg=theme["panel_bg"],
                        fg=theme["fg"],
                        activebackground=theme["grid_select"],
                        activeforeground=theme["grid_select_fg"]
                    )
                except tk.TclError:
                    pass

    def get_data(self):
        """Get the current data as DataFrame"""
        return self.data.copy()

    def add_row(self, row_data):
        """Add a new row to the data"""
        if isinstance(row_data, dict):
            new_row = pd.DataFrame([row_data])
            self.data = pd.concat([self.data, new_row], ignore_index=True)
        elif isinstance(row_data, pd.Series):
            self.data = pd.concat([self.data, row_data.to_frame().T], ignore_index=True)

        self.refresh_display()


class CellEditDialog:
    def __init__(self, parent, column_name, current_value):
        self.result = None

        # Create modern dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"✏️ Edit {column_name}")
        self.dialog.geometry("500x300")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Get theme colors
        if hasattr(parent, 'master') and hasattr(parent.master, 'theme_manager'):
            theme_manager = parent.master.theme_manager
            theme = theme_manager.themes[theme_manager.current_theme]
            bg_color = theme["bg"]
            panel_bg = theme["panel_bg"]
            fg_color = theme["fg"]
            entry_bg = theme["entry_bg"]
            entry_fg = theme["entry_fg"]
            select_bg = theme["grid_select"]
            select_fg = theme["grid_select_fg"]
        else:
            bg_color = "#fafafa"
            panel_bg = "#ffffff"
            fg_color = "#2c3e50"
            entry_bg = "#ffffff"
            entry_fg = "#2c3e50"
            select_bg = "#3498db"
            select_fg = "#ffffff"

        self.dialog.configure(bg=bg_color)

        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))

        # Main container
        main_frame = ttk.Frame(self.dialog, style="Card.TFrame")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(header_frame, text="📝", font=("Segoe UI", 14)).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Label(header_frame, text=f"Edit {column_name}",
                 style="Title.TLabel").pack(side=tk.LEFT)

        # Text widget for multi-line editing
        text_frame = ttk.LabelFrame(main_frame, text="📄 Content")
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        content_frame = ttk.Frame(text_frame)
        content_frame.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Use the theme colors we already extracted
        self.text_widget = tk.Text(content_frame, wrap=tk.WORD, width=50, height=10,
                                  font=("Segoe UI", 10), bg=entry_bg, fg=entry_fg,
                                  selectbackground=select_bg, selectforeground=select_fg,
                                  relief="flat", borderwidth=1)
        self.text_widget.grid(row=0, column=0, sticky="nsew")

        text_scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.text_widget.yview)
        text_scrollbar.grid(row=0, column=1, sticky="ns")
        self.text_widget.configure(yscrollcommand=text_scrollbar.set)

        # Set current value
        self.text_widget.insert(1.0, str(current_value) if pd.notna(current_value) else "")

        # Modern button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")

        btn_container = ttk.Frame(button_frame)
        btn_container.pack(side=tk.RIGHT)

        ttk.Button(btn_container, text="❌ Cancel", command=self.cancel_clicked).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="💾 Save Changes", command=self.ok_clicked,
                  style="Primary.TButton").pack(side=tk.LEFT, padx=5)

        # Focus on text widget
        self.text_widget.focus()

        # Wait for dialog to close
        self.dialog.wait_window()

    def ok_clicked(self):
        value = self.text_widget.get(1.0, tk.END).strip()
        self.result = value if value else None
        self.dialog.destroy()

    def cancel_clicked(self):
        self.dialog.destroy()


class DetailsDialog:
    def __init__(self, parent, row_data):
        # Create modern dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("👁️ Row Details")
        self.dialog.geometry("700x500")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)

        # Get theme colors
        if hasattr(parent, 'master') and hasattr(parent.master, 'theme_manager'):
            theme_manager = parent.master.theme_manager
            theme = theme_manager.themes[theme_manager.current_theme]
            bg_color = theme["bg"]
            panel_bg = theme["panel_bg"]
            fg_color = theme["fg"]
            entry_bg = theme["entry_bg"]
            entry_fg = theme["entry_fg"]
        else:
            bg_color = "#fafafa"
            panel_bg = "#ffffff"
            fg_color = "#2c3e50"
            entry_bg = "#ffffff"
            entry_fg = "#2c3e50"

        self.dialog.configure(bg=bg_color)

        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 100, parent.winfo_rooty() + 100))

        # Main container
        main_frame = ttk.Frame(self.dialog, style="Card.TFrame")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(header_frame, text="📋", font=("Segoe UI", 14)).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Label(header_frame, text="Product Details",
                 style="Title.TLabel").pack(side=tk.LEFT)

        # Content frame with scrollbar
        content_frame = ttk.LabelFrame(main_frame, text="📊 Data Fields")
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        text_container = ttk.Frame(content_frame)
        text_container.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        text_container.grid_rowconfigure(0, weight=1)
        text_container.grid_columnconfigure(0, weight=1)

        # Use the theme colors we already extracted
        text_widget = tk.Text(text_container, wrap=tk.WORD, font=("Segoe UI", 10),
                             bg=entry_bg, fg=entry_fg, relief="flat", borderwidth=1)
        text_widget.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        text_widget.configure(yscrollcommand=scrollbar.set)

        # Display row data with better formatting
        for column, value in row_data.items():
            # Format column names nicely
            formatted_column = column.replace('_', ' ').title()
            text_widget.insert(tk.END, f"📌 {formatted_column}:\n")
            text_widget.insert(tk.END, f"   {value}\n\n")

        text_widget.config(state=tk.DISABLED)

        # Modern close button
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")

        ttk.Button(button_frame, text="✅ Close", command=self.dialog.destroy,
                  style="Primary.TButton").pack(side=tk.RIGHT)