"""
Embedded Browser Widget for Amazon Web Scraper
Uses tkinter with a simple web browser interface
"""

import tkinter as tk
from tkinter import ttk
import webbrowser
import threading
import requests
from urllib.parse import urlparse


class BrowserWidget:
    def __init__(self, parent, theme_manager=None):
        self.parent = parent
        self.theme_manager = theme_manager
        self.current_url = "https://www.amazon.com"

        self.setup_ui()

    def setup_ui(self):
        """Setup the modern browser widget UI"""
        self.parent.grid_rowconfigure(1, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)

        # Navigation frame with modern styling
        nav_container = ttk.Frame(self.parent, style="Card.TFrame")
        nav_container.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))

        nav_frame = ttk.Frame(nav_container)
        nav_frame.pack(fill="x", padx=10, pady=8)
        nav_frame.grid_columnconfigure(1, weight=1)

        # Modern navigation buttons with icons
        ttk.Button(nav_frame, text="⬅️ Back", command=self.go_back, width=10).grid(row=0, column=0, padx=2)

        # URL entry with better styling
        self.url_var = tk.StringVar()
        self.url_var.set(self.current_url)
        self.url_entry = ttk.Entry(nav_frame, textvariable=self.url_var, font=("Segoe UI", 10))
        self.url_entry.grid(row=0, column=1, sticky="ew", padx=8)
        self.url_entry.bind('<Return>', self.navigate_to_url)

        ttk.Button(nav_frame, text="🚀 Go", command=self.navigate_to_url, width=10).grid(row=0, column=2, padx=2)
        ttk.Button(nav_frame, text="🛒 Amazon", command=self.go_to_amazon,
                  style="Primary.TButton", width=12).grid(row=0, column=3, padx=2)

        # Browser content frame with modern styling
        content_container = ttk.LabelFrame(self.parent, text="🌐 Browser Content")
        content_container.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))
        content_container.grid_rowconfigure(0, weight=1)
        content_container.grid_columnconfigure(0, weight=1)

        content_frame = ttk.Frame(content_container)
        content_frame.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Modern themed text area
        if self.theme_manager:
            self.content_text = self.theme_manager.create_themed_text(
                content_frame,
                wrap=tk.WORD,
                state=tk.DISABLED,
                font=("Segoe UI", 10),
                height=12
            )
        else:
            self.content_text = tk.Text(content_frame, wrap=tk.WORD, state=tk.DISABLED,
                                       bg="white", font=("Segoe UI", 10), height=12)

        self.content_text.grid(row=0, column=0, sticky="nsew")

        # Modern scrollbar
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL,
                                 command=self.content_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.content_text.config(yscrollcommand=scrollbar.set)

        # Modern action buttons
        button_frame = ttk.Frame(content_frame)
        button_frame.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        ttk.Button(button_frame, text="🌍 Open in External Browser",
                  command=self.open_external, style="Success.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔍 Check Page Status",
                  command=self.check_page).pack(side=tk.LEFT, padx=5)

        # URL history
        self.url_history = [self.current_url]
        self.history_index = 0

        self.update_content()

    def navigate_to_url(self, event=None):
        """Navigate to the URL in the entry field"""
        url = self.url_var.get().strip()
        if url:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            self.current_url = url
            self.url_var.set(url)

            # Add to history
            if self.history_index < len(self.url_history) - 1:
                self.url_history = self.url_history[:self.history_index + 1]
            self.url_history.append(url)
            self.history_index = len(self.url_history) - 1

            self.update_content()

    def go_back(self):
        """Go back in history"""
        if self.history_index > 0:
            self.history_index -= 1
            self.current_url = self.url_history[self.history_index]
            self.url_var.set(self.current_url)
            self.update_content()

    def go_to_amazon(self):
        """Navigate to Amazon homepage"""
        self.url_var.set("https://www.amazon.com")
        self.navigate_to_url()

    def open_external(self):
        """Open current URL in external browser"""
        try:
            webbrowser.open(self.current_url)
        except Exception as e:
            self.show_error(f"Failed to open browser: {str(e)}")

    def check_page(self):
        """Check if the current page is accessible"""
        threading.Thread(target=self._check_page_thread, daemon=True).start()

    def _check_page_thread(self):
        """Background thread to check page accessibility"""
        try:
            self.parent.after(0, lambda: self.show_message("Checking page..."))

            response = requests.head(self.current_url, timeout=10)
            status = response.status_code

            if status == 200:
                message = f"✓ Page accessible (Status: {status})"
            else:
                message = f"⚠ Page returned status: {status}"

        except requests.RequestException as e:
            message = f"✗ Page check failed: {str(e)}"

        self.parent.after(0, lambda: self.show_message(message))

    def update_content(self):
        """Update the content area with modern styled current URL info"""
        self.content_text.config(state=tk.NORMAL)
        self.content_text.delete(1.0, tk.END)

        content = f"""🔗 Current URL: {self.current_url}

✨ QUICK START GUIDE

1. 🌍 Click "Open in External Browser" to launch your default web browser
2. 🛒 Navigate to any Amazon product page in your browser
3. 📋 Copy the product page URL and paste it in the URL field above
4. 🚀 Click "Go" to update the current URL here
5. 🔍 Click "Scrape Data" in the main toolbar to extract product information

🎯 SCRAPING REQUIREMENTS

✅ Must be on an Amazon product page (not search results)
✅ URL should contain "/dp/" or "/gp/product/"
✅ Product pages contain: titles, prices, ratings, descriptions, images

💡 PRO TIPS

• Use the external browser for full Amazon navigation
• Copy URLs back here for data extraction
• Check page status before scraping
• Multiple products can be scraped into the same table

🌐 Page Status: Ready to check
"""

        self.content_text.insert(1.0, content)
        self.content_text.config(state=tk.DISABLED)

    def show_message(self, message):
        """Show a message in the content area with modern styling"""
        current_content = self.content_text.get(1.0, tk.END)

        # Find the status line and replace it
        lines = current_content.split('\n')
        for i, line in enumerate(lines):
            if line.startswith('🌐 Page Status:'):
                lines[i] = f'🌐 Page Status: {message}'
                break

        self.content_text.config(state=tk.NORMAL)
        self.content_text.delete(1.0, tk.END)
        self.content_text.insert(1.0, '\n'.join(lines))
        self.content_text.config(state=tk.DISABLED)

    def show_error(self, error_message):
        """Show an error message"""
        self.show_message(f"❌ Error: {error_message}")

    def apply_theme(self):
        """Apply theme changes to the browser widget"""
        if self.theme_manager:
            # The text widget is already tracked by theme_manager
            # Just need to update the content display
            self.update_content()

    def get_current_url(self):
        """Get the current URL"""
        return self.current_url

    def is_amazon_url(self, url=None):
        """Check if the current or provided URL is an Amazon URL"""
        check_url = url or self.current_url
        try:
            parsed = urlparse(check_url)
            return 'amazon' in parsed.netloc.lower()
        except:
            return False

    def is_product_page(self, url=None):
        """Check if the URL appears to be an Amazon product page"""
        check_url = url or self.current_url
        return (self.is_amazon_url(check_url) and
                ('/dp/' in check_url or '/gp/product/' in check_url))