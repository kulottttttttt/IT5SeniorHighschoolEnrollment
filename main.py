# main.py

import tkinter as tk
from tkinter import messagebox
import os
import sys
from database import Database
from login import LoginWindow

def main():
    """Main entry point for the SHS Enrollment System"""
    # Create the main window
    root = tk.Tk()
    root.title("SHS Enrollment System")
    
    # Configure window appearance
    root.geometry("400x500")  # Initial size
    root.minsize(400, 500)  # Minimum size
    
    # Center the window
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 400) // 2
    y = (screen_height - 500) // 2
    root.geometry(f"400x500+{x}+{y}")
    
    # Set application icon (if available)
    try:
        if getattr(sys, 'frozen', False):
            application_path = sys._MEIPASS
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        icon_path = os.path.join(application_path, "icon.ico")
        if os.path.exists(icon_path):
            root.iconbitmap(icon_path)
    except Exception:
        pass  # Ignore if icon setting fails
    
    # Initialize database (Connection only)
    try:
        db = Database()     # <-- keep this (connect only)
    except Exception as e:
        messagebox.showerror("Database Error", 
            "Failed to connect to database. Please ensure MySQL is running.\n\n"
            f"Error: {str(e)}")
        root.destroy()
        return

    # (REMOVED the _create_tables() block — the only required fix)

    # Handle window close event
    def on_closing():
        try:
            if 'db' in locals():
                db.close()
            root.quit()
            root.destroy()
        except:
            pass
    
    root.protocol("WM_DELETE_WINDOW", on_closing)

    # Now that the DB connection is ready, open login window
    login_window = LoginWindow(root)
    
    root.mainloop()
        
if __name__ == "__main__":
    main()
