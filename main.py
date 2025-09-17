#!/usr/bin/env python3
"""
Amazon Web Scraper Desktop Application
Main entry point for the application
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow

def main():
    """Main application entry point"""
    try:
        # Create the main application window
        root = tk.Tk()
        app = MainWindow(root)

        # Start the application
        root.mainloop()

    except Exception as e:
        messagebox.showerror("Error", f"Failed to start application: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()