import tkinter as tk
from tkinter import messagebox, font
from database import Database

class LoginWindow:
    def __init__(self, root):
        """Initialize the login window"""
        self.root = root
        self.db = Database()
        
        self.root.title("SHS Enrollment System - Login")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        
        self.center_window()
        
        self.main_frame = tk.Frame(self.root, bg="#f5f7fa")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.create_widgets()
    
    def center_window(self):
        """Center the window on the screen"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        x = (screen_width - 400) // 2
        y = (screen_height - 500) // 2
        
        self.root.geometry(f"400x500+{x}+{y}")
    
    def create_widgets(self):
        """Create login form widgets"""
        header_frame = tk.Frame(self.main_frame, bg="#1a2733", height=100)
        header_frame.pack(fill=tk.X)
        
        title_font = font.Font(family="Segoe UI", size=16, weight="bold")
        school_label = tk.Label(
            header_frame, 
            text="Senior High School\nEnrollment System",
            font=title_font,
            bg="#1a2733",
            fg="white"
        )
        school_label.pack(pady=20)
        
        form_frame = tk.Frame(self.main_frame, bg="#f5f7fa")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)
        
        login_label = tk.Label(
            form_frame,
            text="User Login",
            font=("Segoe UI", 14, "bold"),
            bg="#f5f7fa"
        )
        login_label.pack(pady=(0, 20))
        
        username_label = tk.Label(
            form_frame,
            text="Username:",
            font=("Segoe UI", 10),
            bg="#f5f7fa",
            anchor="w"
        )
        username_label.pack(fill=tk.X, pady=(10, 0))
        
        self.username_entry = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            bd=1,
            highlightthickness=1,
            highlightbackground="#e0e0e0"
        )
        self.username_entry.pack(fill=tk.X, pady=(0, 10))
        
        password_label = tk.Label(
            form_frame,
            text="Password:",
            font=("Segoe UI", 10),
            bg="#f5f7fa",
            anchor="w"
        )
        password_label.pack(fill=tk.X, pady=(10, 0))
        
        self.password_entry = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            bd=1,
            highlightthickness=1,
            highlightbackground="#e0e0e0",
            show="*"
        )
        self.password_entry.pack(fill=tk.X, pady=(0, 20))
        
        login_button = tk.Button(
            form_frame,
            text="Login",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=10,
            pady=5,
            bd=0,
            command=self.login
        )
        login_button.pack(pady=10)
        
        self.root.bind('<Return>', lambda event: self.login())
        
        self.status_var = tk.StringVar()
        status_label = tk.Label(
            form_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            bg="#f5f7fa",
            fg="#e74c3c"
        )
        status_label.pack(pady=10)
        
        footer_frame = tk.Frame(self.main_frame, bg="#1a2733", height=40)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        footer_label = tk.Label(
            footer_frame,
            text="© 2025 SHS Enrollment System",
            font=("Segoe UI", 8),
            bg="#1a2733",
            fg="white"
        )
        footer_label.pack(pady=10)
    
    def login(self):
        """Authenticate user and redirect to appropriate dashboard"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            self.status_var.set("Please enter both username and password")
            return
        
        user = self.db.get_user(username, password)
        
        if user:
            self.root.withdraw()  # Hide login window
            self.open_dashboard(user)
        else:
            self.status_var.set("Invalid username or password")
            self.password_entry.delete(0, tk.END)  # Clear password field
    
    def open_dashboard(self, user):
        """Open the appropriate dashboard based on user role"""
        user_id, username, password, role, name, email, created_at = user
        
        dashboard_window = tk.Toplevel(self.root)
        dashboard_window.protocol("WM_DELETE_WINDOW", self.on_dashboard_close)
        
        if role == "admin":
            from admin import AdminDashboard
            AdminDashboard(dashboard_window, user)
        elif role == "employee":
            from employee import EmployeeDashboard
            EmployeeDashboard(dashboard_window, user)
        elif role == "student":
            from student import StudentDashboard
            StudentDashboard(dashboard_window, user)
    
    def on_dashboard_close(self):
        """Handle dashboard window close event"""
        if messagebox.askokcancel("Quit", "Do you want to quit the application?"):
            self.root.destroy()  # Close the entire application
        else:
            self.root.deiconify()  # Show login window again