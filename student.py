import tkinter as tk
from tkinter import ttk, messagebox, font
import datetime
from database import Database
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from tkinter import filedialog

class StudentDashboard:
    def __init__(self, root, user):
        """Initialize the student dashboard"""
        self.root = root
        self.user = user
        self.db = Database()
        self.cursor = self.db.cursor  # Initialize cursor from Database object
        
        self.user_id, self.username, _, self.role, self.name, self.email, _ = user
        self.student_details = self.get_student_details()
        
        self.root.title(f"SHS Enrollment System - Student: {self.name}")
        self.root.geometry("1000x650")
        self.root.minsize(800, 600)
        
        self.center_window()
        self.create_layout()
        
        if not self.student_details or self.student_details[6] == "Pending":
            self.show_enrollment_page()
        else:
            self.show_dashboard_page()
    
    def get_student_details(self):
        try:
            self.cursor.execute("SELECT * FROM student_details WHERE user_id=%s", (self.user_id,))
            result = self.cursor.fetchone()
            if result:
                return result
            return None
        except Exception as e:
            messagebox.showerror("Database Error", f"Error fetching student details: {str(e)}")
            return None
    
    def center_window(self):
        """Center the window on the screen"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        width = 1000
        height = 650
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_layout(self):
        """Create the main dashboard layout"""
        self.main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=2, sashrelief=tk.RAISED)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        self.sidebar = tk.Frame(self.main_container, bg="#1a2733", width=200)
        self.main_container.add(self.sidebar, width=200)
        self.sidebar.pack_propagate(False)
        
        self.content_area = tk.Frame(self.main_container, bg="#f5f7fa")
        self.main_container.add(self.content_area)
        
        self.create_sidebar()
        self.create_content_frames()
    
    def create_sidebar(self):
        """Create the sidebar with navigation items"""
        header_frame = tk.Frame(self.sidebar, bg="#1a2733", height=100)
        header_frame.pack(fill=tk.X)
        
        app_label = tk.Label(
            header_frame,
            text="SHS Enrollment\nSystem",
            font=("Segoe UI", 14, "bold"),
            bg="#1a2733",
            fg="white"
        )
        app_label.pack(pady=20)
        
        user_frame = tk.Frame(self.sidebar, bg="#1a2733", height=80)
        user_frame.pack(fill=tk.X)
        
        user_label = tk.Label(
            user_frame,
            text=f"Welcome,\n{self.name}",
            font=("Segoe UI", 10),
            bg="#1a2733",
            fg="white"
        )
        user_label.pack(pady=10)
        
        menu_frame = tk.Frame(self.sidebar, bg="#1a2733")
        menu_frame.pack(fill=tk.BOTH, expand=True)
        
        menu_items = [
            ("Dashboard", self.show_dashboard_page),
            ("My Profile", self.show_profile_page),
            ("Enrollment", self.show_enrollment_page),
            ("Subjects & Schedule", self.show_subjects_page),
            ("Payment", self.show_payment_page),
            ("Requirements", self.show_requirements_page),
            ("Student Form 1", self.show_student_form1_page)
        ]
        
        self.menu_buttons = []
        
        for text, command in menu_items:
            button = tk.Button(
                menu_frame,
                text=text,
                font=("Segoe UI", 11),
                bg="#1a2733",
                fg="white",
                bd=0,
                activebackground="#2c3e50",
                activeforeground="white",
                anchor="w",
                padx=15,
                pady=10,
                command=command
            )
            button.pack(fill=tk.X)
            self.menu_buttons.append(button)
        
        logout_frame = tk.Frame(self.sidebar, bg="#1a2733", height=50)
        logout_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        logout_button = tk.Button(
            logout_frame,
            text="Logout",
            font=("Segoe UI", 11),
            bg="#e74c3c",
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            command=self.logout
        )
        logout_button.pack(pady=10)
    
    def create_content_frames(self):
        """Create all content frames (pages)"""
        self.frames = {}
        
        self.frames["dashboard"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["profile"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["enrollment"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["subjects"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["payment"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["requirements"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["student_form1"] = tk.Frame(self.content_area, bg="#f5f7fa")
    
    def show_frame(self, frame_name):
        """Show the selected frame and hide others"""
        for frame in self.frames.values():
            frame.pack_forget()
        
        for button in self.menu_buttons:
            button.configure(bg="#1a2733")
        
        index = list(self.frames.keys()).index(frame_name)
        if index < len(self.menu_buttons):
            self.menu_buttons[index].configure(bg="#2c3e50")
        self.frames[frame_name].pack(fill=tk.BOTH, expand=True)
    
    def show_dashboard_page(self):
        """Show the student dashboard"""
        self.student_details = self.get_student_details()
        
        self.show_frame("dashboard")
        
        for widget in self.frames["dashboard"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["dashboard"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Student Dashboard",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        current_time = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
        time_label = tk.Label(
            header_frame,
            text=current_time,
            font=("Segoe UI", 10),
            bg="#f5f7fa"
        )
        time_label.pack(side=tk.RIGHT)
        
        if not self.student_details:
            content_frame = tk.Frame(self.frames["dashboard"], bg="white")
            content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            welcome_label = tk.Label(
                content_frame,
                text="Welcome to SHS Enrollment System!",
                font=("Segoe UI", 18, "bold"),
                bg="white"
            )
            welcome_label.pack(pady=(50, 10))
            
            message_label = tk.Label(
                content_frame,
                text="You need to complete your enrollment to continue.",
                font=("Segoe UI", 12),
                bg="white"
            )
            message_label.pack(pady=10)
            
            enroll_button = tk.Button(
                content_frame,
                text="Start Enrollment",
                font=("Segoe UI", 12, "bold"),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            )
            enroll_button.pack(pady=20)
            
            return
        
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        strand_name = "Not Assigned"
        section_name = "Not Assigned"
        
        if strand_id:
            self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_id,))
            strand = self.cursor.fetchone()
            if strand:
                strand_name = f"{strand[0]} - {strand[1]}"
        
        if section_id:
            self.cursor.execute("SELECT name FROM sections WHERE id=%s", (section_id,))
            section = self.cursor.fetchone()
            if section:
                section_name = section[0]
        
        content_frame = tk.Frame(self.frames["dashboard"], bg="#f5f7fa")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(0, weight=1)
        content_frame.rowconfigure(1, weight=1)
        
        self.create_info_card(content_frame, 0, 0, "Student Information", [
            ("Name", self.name),
            ("Student Type", student_type),
            ("LRN", lrn or "Not provided"),
            ("Status", status)
        ])
        
        self.create_info_card(content_frame, 0, 1, "Academic Information", [
            ("Strand", strand_name),
            ("Section", section_name),
            ("School Year", "2025-2026"),
            ("Semester", "First")
        ])
        
        requirements = self.db.get_student_requirements(id)
        req_count = len(requirements) if requirements else 0
        submitted_count = sum(1 for req in requirements if req[4]) if requirements else 0
        
        self.create_info_card(content_frame, 1, 0, "Requirements Status", [
            ("Submitted", f"{submitted_count}/{req_count}"),
            ("Status", "Complete" if requirements_complete else "Incomplete"),
            ("", ""),
            ("", "")
        ])
        
        enrollment = self.db.get_student_enrollment(id)
        if enrollment:
            enrollment_id = enrollment[0]
            enrollment_subjects = self.db.get_enrollment_subjects(enrollment_id)
            
            self.create_info_card(content_frame, 1, 1, "Subject Information", [
                ("Total Subjects", str(len(enrollment_subjects))),
                ("Next Class", self.get_next_class(enrollment_subjects)),
                ("", ""),
                ("", "")
            ])
        else:
            self.create_info_card(content_frame, 1, 1, "Subject Information", [
                ("Total Subjects", "0"),
                ("Next Class", "None"),
                ("", ""),
                ("", "")
            ])
    
    def create_info_card(self, parent, row, col, title, data_list):
        """Create an information card"""
        card = tk.Frame(parent, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        header_frame = tk.Frame(card, bg="#3498db")
        header_frame.pack(fill=tk.X)
        
        header_label = tk.Label(
            header_frame,
            text=title,
            font=("Segoe UI", 13, "bold"),
            bg="#3498db",
            fg="white",
            padx=10,
            pady=5
        )
        header_label.pack(anchor="w")
        
        content_frame = tk.Frame(card, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        for i, (label_text, value_text) in enumerate(data_list):
            if label_text:
                label = tk.Label(
                    content_frame,
                    text=f"{label_text}:",
                    font=("Segoe UI", 10),
                    bg="white",
                    anchor="w"
                )
                label.grid(row=i, column=0, sticky="w", pady=5)
                
                value = tk.Label(
                    content_frame,
                    text=value_text,
                    font=("Segoe UI", 10, "bold"),
                    bg="white",
                    anchor="w"
                )
                value.grid(row=i, column=1, padx=10, sticky="w", pady=5)
    
    def get_next_class(self, subjects):
        """Get the next scheduled class"""
        if not subjects:
            return "No classes scheduled"
        
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.strftime("%A")
        
        today_classes = [
            subject for subject in subjects 
            if subject[8] == current_day  # day is at index 8
        ]
        
        if not today_classes:
            return "No more classes today"

        upcoming = [
            subject for subject in today_classes 
            if subject[9] > current_time  # start_time is at index 9
        ]
        
        if not upcoming:
            return "No more classes today"
        
        next_class = min(upcoming, key=lambda x: x[9])  # sort by start_time
        subject_name = next_class[5]  # subject_name is at index 5
        start_time = next_class[9]   # start_time is at index 9
        
        return f"{subject_name} at {start_time}"
    
    def show_profile_page(self):
        """Show student profile page"""
        self.student_details = self.get_student_details()
        
        self.show_frame("profile")
        
        for widget in self.frames["profile"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["profile"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="My Profile",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        content_frame = tk.Frame(self.frames["profile"], bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        if not self.student_details:
            message_label = tk.Label(
                content_frame,
                text="Please complete your enrollment first.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            
            enroll_button = tk.Button(
                content_frame,
                text="Go to Enrollment",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            )
            enroll_button.pack(pady=20)
            
            return
        
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        profile_container = tk.Frame(content_frame, bg="white")
        profile_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        left_column = tk.Frame(profile_container, bg="white", width=300)
        left_column.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        profile_placeholder = tk.Frame(left_column, bg="#bdc3c7", width=150, height=150)
        profile_placeholder.pack(pady=20)
        
        placeholder_text = tk.Label(
            profile_placeholder,
            text="Profile\nPhoto",
            font=("Segoe UI", 12),
            bg="#bdc3c7",
            fg="#7f8c8d"
        )
        placeholder_text.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        info_frame = tk.Frame(left_column, bg="white")
        info_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(info_frame, text=self.name, font=("Segoe UI", 14, "bold"), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Student ID: {id}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=(5, 0))
        tk.Label(info_frame, text=f"Username: {self.username}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=(5, 0))
        tk.Label(info_frame, text=f"Email: {self.email or 'Not provided'}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=(5, 0))
        right_column = tk.Frame(profile_container, bg="white")
        right_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        personal_frame = tk.LabelFrame(right_column, text="Personal Information", bg="white", font=("Segoe UI", 12, "bold"))
        personal_frame.pack(fill=tk.X, pady=(0, 20))
        strand_name = "Not Assigned"
        section_name = "Not Assigned"
        
        if strand_id:
            self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_id,))
            strand = self.cursor.fetchone()
            if strand:
                strand_name = f"{strand[0]} - {strand[1]}"
        
        if section_id:
            self.cursor.execute("SELECT name FROM sections WHERE id=%s", (section_id,))
            section = self.cursor.fetchone()
            if section:
                section_name = section[0]
        
        personal_grid = tk.Frame(personal_frame, bg="white")
        personal_grid.pack(fill=tk.X, padx=20, pady=15)
        
        personal_grid.columnconfigure(0, weight=1)
        personal_grid.columnconfigure(1, weight=1)
        
        field_data = [
            ("Student Type", student_type),
            ("LRN", lrn or "Not provided"),
            ("Strand", strand_name),
            ("Section", section_name)
        ]
        
        row = 0
        for i, (label_text, value_text) in enumerate(field_data):
            r = i // 2
            c = i % 2
            
            field_frame = tk.Frame(personal_grid, bg="white")
            field_frame.grid(row=r, column=c, padx=10, pady=5, sticky="w")
            
            tk.Label(field_frame, text=f"{label_text}:", font=("Segoe UI", 10), bg="white").pack(anchor="w")
            tk.Label(field_frame, text=value_text, font=("Segoe UI", 10, "bold"), bg="white").pack(anchor="w")
        
        enrollment_frame = tk.LabelFrame(right_column, text="Enrollment Information", bg="white", font=("Segoe UI", 12, "bold"))
        enrollment_frame.pack(fill=tk.X, pady=(0, 20))
        
        enrollment_grid = tk.Frame(enrollment_frame, bg="white")
        enrollment_grid.pack(fill=tk.X, padx=20, pady=15)
        
        enrollment = self.db.get_student_enrollment(id)
        
        if enrollment:
            (enrollment_id, student_id, academic_year, semester, date_enrolled, enroll_status) = enrollment
            
            tk.Label(enrollment_grid, text=f"Academic Year: {academic_year}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=2)
            tk.Label(enrollment_grid, text=f"Semester: {semester}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=2)
            tk.Label(enrollment_grid, text=f"Date Enrolled: {date_enrolled}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=2)
            tk.Label(enrollment_grid, text=f"Enrollment Status: {enroll_status}", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=2)
        else:
            tk.Label(enrollment_grid, text="No enrollment data available.", font=("Segoe UI", 10), bg="white").pack(anchor="w", pady=10)
        button_frame = tk.Frame(right_column, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        
        edit_button = tk.Button(
            button_frame,
            text="Edit Profile",
            font=("Segoe UI", 10),
            bg="#3498db",
            fg="white",
            padx=15,
            pady=5,
            command=self.edit_profile
        )
        edit_button.pack(side=tk.RIGHT)
    
    def edit_profile(self):
        """Edit student profile"""
        if not self.student_details:
            messagebox.showinfo("Edit Profile", "Please complete your enrollment first.")
            return
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Profile")
        edit_window.geometry("500x400")
        edit_window.minsize(500, 400)
        
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 400) // 2
        edit_window.geometry(f"500x400+{x}+{y}")
        
        main_frame = tk.Frame(edit_window, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        header_label = tk.Label(
            main_frame,
            text="Edit Profile",
            font=("Segoe UI", 14, "bold"),
            bg="white"
        )
        header_label.pack(pady=10)
        
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        tk.Label(form_frame, text="Full Name:", font=("Segoe UI", 10), bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(form_frame, font=("Segoe UI", 11))
        name_entry.insert(0, self.name)
        name_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="Email:", font=("Segoe UI", 10), bg="white", anchor="w").pack(fill=tk.X)
        email_entry = tk.Entry(form_frame, font=("Segoe UI", 11))
        email_entry.insert(0, self.email or "")
        email_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="LRN (Learning Reference Number):", font=("Segoe UI", 10), bg="white", anchor="w").pack(fill=tk.X)
        lrn_entry = tk.Entry(form_frame, font=("Segoe UI", 11))
        lrn_entry.insert(0, lrn or "")
        lrn_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="New Password (leave blank to keep current):", font=("Segoe UI", 10), bg="white", anchor="w").pack(fill=tk.X)
        password_entry = tk.Entry(form_frame, font=("Segoe UI", 11), show="*")
        password_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="Confirm Password:", font=("Segoe UI", 10), bg="white", anchor="w").pack(fill=tk.X)
        confirm_password_entry = tk.Entry(form_frame, font=("Segoe UI", 11), show="*")
        confirm_password_entry.pack(fill=tk.X, pady=(0, 10))
        
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        
        cancel_button = tk.Button(
            button_frame,
            text="Cancel",
            font=("Segoe UI", 11),
            bg="#e74c3c",
            fg="white",
            command=edit_window.destroy
        )
        cancel_button.pack(side=tk.LEFT)
        
        save_button = tk.Button(
            button_frame,
            text="Save Changes",
            font=("Segoe UI", 11),
            bg="#27ae60",
            fg="white",
            command=lambda: self.save_profile_changes(
                name_entry.get(),
                email_entry.get(),
                lrn_entry.get(),
                password_entry.get(),
                confirm_password_entry.get(),
                edit_window
            )
        )
        save_button.pack(side=tk.RIGHT)
    
    def save_profile_changes(self, name, email, lrn, password, confirm_password, window):
        """Save profile changes"""
        if not name:
            messagebox.showerror("Error", "Name cannot be empty.")
            return
        
        if password and password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        
        messagebox.showinfo("Success", "Profile updated successfully.")
        window.destroy()
        
        self.show_profile_page()
    
    def show_enrollment_page(self):
        """Show enrollment page with multi-step form"""
        self.student_details = self.get_student_details()
        
        self.show_frame("enrollment")
        
        for widget in self.frames["enrollment"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["enrollment"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Enrollment",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        content_frame = tk.Frame(self.frames["enrollment"], bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # If already enrolled and confirmed, show status
        if self.student_details and self.student_details[6] == "Confirmed":
            complete_frame = tk.Frame(content_frame, bg="white")
            complete_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
            
            success_label = tk.Label(
                complete_frame,
                text="✓",
                font=("Segoe UI", 48, "bold"),
                fg="#2ecc71",
                bg="white"
            )
            success_label.pack(pady=(50, 20))
            
            tk.Label(
                complete_frame,
                text="Enrollment Complete!",
                font=("Segoe UI", 18, "bold"),
                bg="white"
            ).pack(pady=(0, 10))
            
            tk.Label(
                complete_frame,
                text="Your enrollment has been confirmed by the administration.",
                font=("Segoe UI", 12),
                bg="white"
            ).pack(pady=(0, 20))
            
            details_frame = tk.Frame(complete_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
            details_frame.pack(pady=20, padx=50)
            
            strand_name = "Not Assigned"
            section_name = "Not Assigned"
            
            if self.student_details[4]:  # strand_id
                self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (self.student_details[4],))
                strand = self.cursor.fetchone()
                if strand:
                    strand_name = f"{strand[0]} - {strand[1]}"
            
            if self.student_details[5]:  # section_id
                self.cursor.execute("SELECT name FROM sections WHERE id=%s", (self.student_details[5],))
                section = self.cursor.fetchone()
                if section:
                    section_name = section[0]
            
            details = [
                ("Student Type", self.student_details[2]),  # student_type
                ("Strand", strand_name),
                ("Section", section_name),
                ("Status", self.student_details[6])  # status
            ]
            
            for i, (label_text, value_text) in enumerate(details):
                tk.Label(details_frame, text=f"{label_text}:", font=("Segoe UI", 11), bg="white", anchor="e").grid(
                    row=i, column=0, padx=(20, 10), pady=5, sticky="e"
                )
                tk.Label(details_frame, text=value_text, font=("Segoe UI", 11, "bold"), bg="white", anchor="w").grid(
                    row=i, column=1, padx=(0, 20), pady=5, sticky="w"
                )
            
            view_button = tk.Button(
                complete_frame,
                text="View My Subjects and Schedule",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_subjects_page
            )
            view_button.pack(pady=20)
            
            return
        
        if self.student_details and self.student_details[6] == "Pending":
            pending_frame = tk.Frame(content_frame, bg="white")
            pending_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
            
            pending_label = tk.Label(
                pending_frame,
                text="⌛",
                font=("Segoe UI", 48),
                fg="#f39c12",
                bg="white"
            )
            pending_label.pack(pady=(50, 20))
            
            tk.Label(
                pending_frame,
                text="Enrollment Pending",
                font=("Segoe UI", 18, "bold"),
                bg="white"
            ).pack(pady=(0, 10))
            
            tk.Label(
                pending_frame,
                text="Your enrollment is being processed by the administration.",
                font=("Segoe UI", 12),
                bg="white"
            ).pack(pady=(0, 20))
            
            details_frame = tk.Frame(pending_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
            details_frame.pack(pady=20, padx=50)
            
            strand_name = "Not Assigned"
            section_name = "Not Assigned"
            
            if self.student_details[4]:  # strand_id
                self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (self.student_details[4],))
                strand = self.cursor.fetchone()
                if strand:
                    strand_name = f"{strand[0]} - {strand[1]}"
            
            if self.student_details[5]:  # section_id
                self.cursor.execute("SELECT name FROM sections WHERE id=%s", (self.student_details[5],))
                section = self.cursor.fetchone()
                if section:
                    section_name = section[0]
            
            details = [
                ("Student Type", self.student_details[2]),  # student_type
                ("Strand", strand_name),
                ("Section", section_name),
                ("Status", self.student_details[6])  # status
            ]
            
            for i, (label_text, value_text) in enumerate(details):
                tk.Label(details_frame, text=f"{label_text}:", font=("Segoe UI", 11), bg="white", anchor="e").grid(
                    row=i, column=0, padx=(20, 10), pady=5, sticky="e"
                )
                tk.Label(details_frame, text=value_text, font=("Segoe UI", 11, "bold"), bg="white", anchor="w").grid(
                    row=i, column=1, padx=(0, 20), pady=5, sticky="w"
                )
            
            requirements_complete = self.student_details[7]
            
            status_frame = tk.Frame(pending_frame, bg="white")
            status_frame.pack(pady=10)
            
            tk.Label(
                status_frame,
                text="Requirements Status:",
                font=("Segoe UI", 12),
                bg="white"
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            tk.Label(
                status_frame,
                text="Complete" if requirements_complete else "Incomplete",
                font=("Segoe UI", 12, "bold"),
                bg="white",
                fg="#2ecc71" if requirements_complete else "#e74c3c"
            ).pack(side=tk.LEFT)
            
            if not requirements_complete:
                req_button = tk.Button(
                    pending_frame,
                    text="Submit Requirements",
                    font=("Segoe UI", 12),
                    bg="#3498db",
                    fg="white",
                    padx=20,
                    pady=10,
                    command=self.show_requirements_page
                )
                req_button.pack(pady=20)
            
            return
        
        if self.student_details and self.student_details[6] == "Rejected":
            rejected_frame = tk.Frame(content_frame, bg="white")
            rejected_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
            
            rejected_label = tk.Label(
                rejected_frame,
                text="✗",
                font=("Segoe UI", 48, "bold"),
                fg="#e74c3c",
                bg="white"
            )
            rejected_label.pack(pady=(50, 20))
            
            tk.Label(
                rejected_frame,
                text="Enrollment Rejected",
                font=("Segoe UI", 18, "bold"),
                bg="white"
            ).pack(pady=(0, 10))
            
            tk.Label(
                rejected_frame,
                text="Your enrollment application has been rejected. Please contact the administration for more information.",
                font=("Segoe UI", 12),
                bg="white",
                wraplength=400
            ).pack(pady=(0, 20))
            
            retry_button = tk.Button(
                rejected_frame,
                text="Start New Application",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.start_new_enrollment
            )
            retry_button.pack(pady=20)
            
            return
        
        steps_frame = tk.Frame(content_frame, bg="white")
        steps_frame.pack(fill=tk.X, pady=10)
        
        step_labels = ["Student Type", "Strand Selection", "Confirmation"]
        step_indicators = []
        
        for i, step_text in enumerate(step_labels):
            indicator_frame = tk.Frame(steps_frame, bg="white")
            indicator_frame.pack(side=tk.LEFT, expand=True)
            
            indicator = tk.Canvas(indicator_frame, width=30, height=30, bg="white", highlightthickness=0)
            indicator.create_oval(5, 5, 25, 25, fill="#bdc3c7", outline="")
            indicator.create_text(15, 15, text=str(i+1), fill="white", font=("Segoe UI", 9, "bold"))
            indicator.pack()
            
            tk.Label(indicator_frame, text=step_text, bg="white", font=("Segoe UI", 9)).pack(pady=(5, 0))
            
            step_indicators.append(indicator)
        
        for i in range(len(step_labels) - 1):
            line_canvas = tk.Canvas(steps_frame, width=50, height=30, bg="white", highlightthickness=0)
            line_canvas.create_line(0, 15, 50, 15, fill="#bdc3c7")
            line_canvas.pack(side=tk.LEFT)
        
        step_indicators[0].itemconfig(1, fill="#3498db")
        form_container = tk.Frame(content_frame, bg="white")
        form_container.pack(fill=tk.BOTH, expand=True, pady=20)
        
        step1_frame = tk.Frame(form_container, bg="white")
        step1_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(
            step1_frame,
            text="Select Student Type",
            font=("Segoe UI", 14, "bold"),
            bg="white"
        ).pack(pady=(20, 30))
        
        student_type_var = tk.StringVar(value="New")
        
        new_frame = tk.Frame(step1_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1, cursor="hand2")
        new_frame.pack(fill=tk.X, padx=100, pady=10)
        
        new_radio = tk.Radiobutton(
            new_frame,
            text="New Student",
            variable=student_type_var,
            value="New",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            anchor="w",
            padx=20,
            pady=15
        )
        new_radio.pack(fill=tk.X)
        
        tk.Label(
            new_frame,
            text="First time enrolling in this school",
            font=("Segoe UI", 10),
            bg="white",
            anchor="w",
            padx=50
        ).pack(fill=tk.X, pady=(0, 15))
        
        new_frame.bind("<Button-1>", lambda e: student_type_var.set("New"))
        
        old_frame = tk.Frame(step1_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1, cursor="hand2")
        old_frame.pack(fill=tk.X, padx=100, pady=10)
        
        old_radio = tk.Radiobutton(
            old_frame,
            text="Old Student",
            variable=student_type_var,
            value="Old",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            anchor="w",
            padx=20,
            pady=15
        )
        old_radio.pack(fill=tk.X)
        
        tk.Label(
            old_frame,
            text="Continuing student of this school",
            font=("Segoe UI", 10),
            bg="white",
            anchor="w",
            padx=50
        ).pack(fill=tk.X, pady=(0, 15))
        
        old_frame.bind("<Button-1>", lambda e: student_type_var.set("Old"))
        
        button_frame1 = tk.Frame(step1_frame, bg="white")
        button_frame1.pack(fill=tk.X, pady=30, padx=100)
        
        next_button1 = tk.Button(
            button_frame1,
            text="Next",
            font=("Segoe UI", 12),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            command=lambda: self.show_enrollment_step2(step1_frame, step2_frame, step_indicators, student_type_var.get())
        )
        next_button1.pack(side=tk.RIGHT)
        
        step2_frame = tk.Frame(form_container, bg="white")
        
        tk.Label(
            step2_frame,
            text="Select Strand",
            font=("Segoe UI", 14, "bold"),
            bg="white"
        ).pack(pady=(20, 30))
        
        strand_var = tk.StringVar()
        strand_frames = []
        
        strands = self.db.get_all_strands()
        
        for strand in strands:
            strand_id, code, name, description = strand
            
            strand_frame = tk.Frame(step2_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1, cursor="hand2")
            strand_frame.pack(fill=tk.X, padx=100, pady=10)
            
            strand_radio = tk.Radiobutton(
                strand_frame,
                text=f"{code} - {name}",
                variable=strand_var,
                value=str(strand_id),
                font=("Segoe UI", 12, "bold"),
                bg="white",
                anchor="w",
                padx=20,
                pady=15
            )
            strand_radio.pack(fill=tk.X)
            
            tk.Label(
                strand_frame,
                text=description or "No description available",
                font=("Segoe UI", 10),
                bg="white",
                anchor="w",
                padx=50,
                wraplength=400
            ).pack(fill=tk.X, pady=(0, 15))
            
            strand_frame.bind("<Button-1>", lambda e, sid=str(strand_id): strand_var.set(sid))
            
            strand_frames.append(strand_frame)
        
        button_frame2 = tk.Frame(step2_frame, bg="white")
        button_frame2.pack(fill=tk.X, pady=30, padx=100)
        
        back_button2 = tk.Button(
            button_frame2,
            text="Back",
            font=("Segoe UI", 12),
            bg="#7f8c8d",
            fg="white",
            padx=20,
            pady=8,
            command=lambda: self.show_enrollment_step1(step2_frame, step1_frame, step_indicators)
        )
        back_button2.pack(side=tk.LEFT)
        
        next_button2 = tk.Button(
            button_frame2,
            text="Next",
            font=("Segoe UI", 12),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            command=lambda: self.show_enrollment_step3(step2_frame, step3_frame, step_indicators, student_type_var, strand_var)
        )
        next_button2.pack(side=tk.RIGHT)
        
        step3_frame = tk.Frame(form_container, bg="white")
        
        tk.Label(
            step3_frame,
            text="Confirm Your Enrollment",
            font=("Segoe UI", 14, "bold"),
            bg="white"
        ).pack(pady=(20, 30))
        
        summary_frame = tk.Frame(step3_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        summary_frame.pack(fill=tk.X, padx=100, pady=10)
        
        tk.Label(summary_frame, text="Summary:", font=("Segoe UI", 12, "bold"), bg="white", anchor="w").pack(fill=tk.X, padx=20, pady=(15, 10))
        
        summary_labels = {}
        
        for field in ["Student Type", "Strand", "Requirements Status"]:
            field_frame = tk.Frame(summary_frame, bg="white")
            field_frame.pack(fill=tk.X, padx=20, pady=5)
            
            tk.Label(field_frame, text=f"{field}:", width=20, font=("Segoe UI", 11), bg="white", anchor="w").pack(side=tk.LEFT)
            
            value_label = tk.Label(field_frame, text="", font=("Segoe UI", 11, "bold"), bg="white", anchor="w")
            value_label.pack(side=tk.LEFT, padx=(10, 0))
            
            summary_labels[field] = value_label
        
        tk.Label(summary_frame, text="", bg="white").pack(pady=(0, 15))
        
        warning_frame = tk.Frame(step3_frame, bg="#fff3cd", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        warning_frame.pack(fill=tk.X, padx=100, pady=20)
        
        tk.Label(
            warning_frame,
            text="⚠️ Important Note",
            font=("Segoe UI", 12, "bold"),
            bg="#fff3cd",
            fg="#856404",
            anchor="w"
        ).pack(fill=tk.X, padx=20, pady=(15, 5))
        
        tk.Label(
            warning_frame,
            text="You must submit all required documents to complete your enrollment. "
                 "Your enrollment status will remain 'Pending' until all requirements are reviewed and approved.",
            font=("Segoe UI", 10),
            bg="#fff3cd",
            fg="#856404",
            anchor="w",
            wraplength=500,
            justify=tk.LEFT
        ).pack(fill=tk.X, padx=20, pady=(0, 15))
        
        button_frame3 = tk.Frame(step3_frame, bg="white")
        button_frame3.pack(fill=tk.X, pady=30, padx=100)
        
        back_button3 = tk.Button(
            button_frame3,
            text="Back",
            font=("Segoe UI", 12),
            bg="#7f8c8d",
            fg="white",
            padx=20,
            pady=8,
            command=lambda: self.show_enrollment_step2(step3_frame, step2_frame, step_indicators, student_type_var.get())
        )
        back_button3.pack(side=tk.LEFT)
        
        submit_button = tk.Button(
            button_frame3,
            text="Submit Enrollment",
            font=("Segoe UI", 12, "bold"),
            bg="#27ae60",
            fg="white",
            padx=20,
            pady=8,
            command=lambda: self.submit_enrollment(student_type_var.get(), strand_var.get())
        )
        submit_button.pack(side=tk.RIGHT)
    
    def show_enrollment_step1(self, current_frame, next_frame, indicators):
        """Show step 1 of enrollment"""
        current_frame.pack_forget()
        next_frame.pack(fill=tk.BOTH, expand=True)
        
        # Update indicators
        for i, indicator in enumerate(indicators):
            indicator.itemconfig(1, fill="#bdc3c7")  # Reset all
        
        indicators[0].itemconfig(1, fill="#3498db")  # Highlight step 1
    
    def show_enrollment_step2(self, current_frame, next_frame, indicators, student_type):
        """Show step 2 of enrollment"""
        current_frame.pack_forget()
        next_frame.pack(fill=tk.BOTH, expand=True)
        
        # Update indicators
        for i, indicator in enumerate(indicators):
            indicator.itemconfig(1, fill="#bdc3c7")  # Reset all
        
        indicators[0].itemconfig(1, fill="#2ecc71")  # Mark step 1 as complete
        indicators[1].itemconfig(1, fill="#3498db")  # Highlight step 2
    
    def show_enrollment_step3(self, current_frame, next_frame, indicators, student_type_var, strand_var):
        """Show step 3 of enrollment"""
        # Validate strand selection
        if not strand_var.get():
            messagebox.showerror("Error", "Please select a strand to continue.")
            return
        
        current_frame.pack_forget()
        next_frame.pack(fill=tk.BOTH, expand=True)
        
        # Update indicators
        for i, indicator in enumerate(indicators):
            indicator.itemconfig(1, fill="#bdc3c7")  # Reset all
        
        indicators[0].itemconfig(1, fill="#2ecc71")  # Mark step 1 as complete
        indicators[1].itemconfig(1, fill="#2ecc71")  # Mark step 2 as complete
        indicators[2].itemconfig(1, fill="#3498db")  # Highlight step 3
        
        # Update summary
        summary_labels = {}
        for widget in next_frame.winfo_children():
            if isinstance(widget, tk.Frame) and widget.winfo_children():
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        for grandchild in child.winfo_children():
                            if isinstance(grandchild, tk.Label) and grandchild.cget("text").endswith(":"):
                                field = grandchild.cget("text").rstrip(":")
                                # Get the value label (next sibling)
                                for sibling in child.winfo_children():
                                    if sibling != grandchild and isinstance(sibling, tk.Label):
                                        summary_labels[field] = sibling
                                        break
        
        # Fill in summary values
        if "Student Type" in summary_labels:
            summary_labels["Student Type"].config(text=student_type_var.get())
        
        if "Strand" in summary_labels and strand_var.get():
            # Get strand information
            self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_var.get(),))
            strand = self.cursor.fetchone()
            if strand:
                summary_labels["Strand"].config(text=f"{strand[0]} - {strand[1]}")
        
        if "Requirements Status" in summary_labels:
            summary_labels["Requirements Status"].config(text="Pending", fg="#f39c12")
    
    def submit_enrollment(self, student_type, strand_id):
        """Submit the enrollment application"""
        if not strand_id:
            messagebox.showerror("Error", "Please select a strand to continue.")
            return
        
        try:
            # Check if student details already exist
            if self.student_details:
                # Update existing record
                self.cursor.execute("""
                    UPDATE student_details
                    SET student_type=%s, strand_id=%s, status='Pending'
                    WHERE user_id=%s
                """, (student_type, strand_id, self.user_id))
            else:
                # Add new student details
                self.db.add_student_details(self.user_id, student_type, None, strand_id, None)
            
            self.db.commit()
            
            messagebox.showinfo("Success", "Your enrollment has been submitted successfully. You will be redirected to submit your requirements.")
            
            # Refresh student details
            self.student_details = self.get_student_details()
            
            # Show requirements page
            self.show_requirements_page()
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while submitting your enrollment: {str(e)}")
    
    def start_new_enrollment(self):
        """Start a new enrollment application after rejection"""
        try:
            # Update student status to allow re-enrollment
            if self.student_details:
                self.cursor.execute("""
                    UPDATE student_details
                    SET status='Pending'
                    WHERE user_id=%s
                """, (self.user_id,))
                
                self.db.commit()
            
            # Refresh student details
            self.student_details = self.get_student_details()
            
            # Show enrollment page again
            self.show_enrollment_page()
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def show_subjects_page(self):
        """Show the subjects and schedules page"""
        # Refresh student details
        self.student_details = self.get_student_details()
        
        self.show_frame("subjects")
        
        # Clear existing widgets
        for widget in self.frames["subjects"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["subjects"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="My Subjects & Schedule",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        if not self.student_details or self.student_details[6] != "Confirmed":
            content_frame = tk.Frame(self.frames["subjects"], bg="white")
            content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            message_label = tk.Label(
                content_frame,
                text="Your enrollment must be confirmed to view subjects and schedule.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            
            status_text = "Not Enrolled" if not self.student_details else self.student_details[6]
            
            status_frame = tk.Frame(content_frame, bg="white")
            status_frame.pack(pady=20)
            
            tk.Label(
                status_frame,
                text="Current Status:",
                font=("Segoe UI", 12),
                bg="white"
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            status_color = "#e74c3c"
            if status_text == "Confirmed":
                status_color = "#2ecc71"
            elif status_text == "Pending":
                status_color = "#f39c12"
            
            tk.Label(
                status_frame,
                text=status_text,
                font=("Segoe UI", 12, "bold"),
                bg="white",
                fg=status_color
            ).pack(side=tk.LEFT)
            
            enroll_button = tk.Button(
                content_frame,
                text="Go to Enrollment",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            )
            enroll_button.pack(pady=20)
            
            return
        
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        enrollment = self.db.get_student_enrollment(id)
        
        content_frame = tk.Frame(self.frames["subjects"], bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        if not enrollment:
            message_label = tk.Label(
                content_frame,
                text="No subjects or schedule found for your enrollment.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            
            return
        
        enrollment_id, student_id, academic_year, semester, date_enrolled, enroll_status = enrollment
        
        student_info_frame = tk.Frame(content_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        student_info_frame.pack(fill=tk.X, pady=(0, 20))
        
        strand_name = "Not Assigned"
        section_name = "Not Assigned"
        
        if strand_id:
            self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_id,))
            strand = self.cursor.fetchone()
            if strand:
                strand_name = f"{strand[0]} - {strand[1]}"
        
        if section_id:
            self.cursor.execute("SELECT name FROM sections WHERE id=%s", (section_id,))
            section = self.cursor.fetchone()
            if section:
                section_name = section[0]
        
        info_grid = tk.Frame(student_info_frame, bg="white")
        info_grid.pack(fill=tk.X, padx=20, pady=15)
        
        info_items = [
            ("Name:", self.name),
            ("Strand:", strand_name),
            ("Section:", section_name),
            ("Academic Year:", academic_year),
            ("Semester:", semester)
        ]
        
        for i, (label_text, value_text) in enumerate(info_items):
            row = i // 3
            col = i % 3
            
            label_frame = tk.Frame(info_grid, bg="white")
            label_frame.grid(row=row, column=col, padx=10, pady=5, sticky="w")
            
            tk.Label(label_frame, text=label_text, font=("Segoe UI", 10), bg="white").pack(side=tk.LEFT)
            tk.Label(label_frame, text=value_text, font=("Segoe UI", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=(5, 0))
        tab_control = ttk.Notebook(content_frame)
        tab_control.pack(fill=tk.BOTH, expand=True)
        
        subjects_tab = tk.Frame(tab_control, bg="white")
        tab_control.add(subjects_tab, text="Subject List")
        
        schedule_tab = tk.Frame(tab_control, bg="white")
        tab_control.add(schedule_tab, text="Weekly Schedule")
        
        subjects = self.db.get_enrollment_subjects(enrollment_id)
        
        style = ttk.Style()
        style.configure("Treeview", font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        if subjects:
            columns = ("Code", "Subject", "Units", "Day", "Time", "Section")
            subject_tree = ttk.Treeview(subjects_tab, columns=columns, show="headings")
            
            for col in columns:
                subject_tree.heading(col, text=col)
                subject_tree.column(col, width=100 if col == "Units" else 150)
            
            scrollbar = ttk.Scrollbar(subjects_tab, orient="vertical", command=subject_tree.yview)
            subject_tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            subject_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            for subject in subjects:
                time_str = f"{subject[9]} - {subject[10]}"  # start_time and end_time at indices 9,10
                subject_tree.insert("", tk.END, values=(
                    subject[4],  # subject_code at index 4
                    subject[5],  # subject_name at index 5
                    "3",          # Default units
                    subject[8],  # day at index 8
                    time_str,
                    subject[11]   # section_name at index 11
                ))
        else:
            no_subjects_label = tk.Label(
                subjects_tab,
                text="No subjects have been assigned to you yet.",
                font=("Segoe UI", 12),
                bg="white"
            )
            no_subjects_label.pack(pady=100)
        
        if subjects:
            schedule_frame = tk.Frame(schedule_tab, bg="white")
            schedule_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
            
            time_slots = [
                "07:00 AM", "08:00 AM", "09:00 AM", "10:00 AM", "11:00 AM", 
                "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"
            ]
            
            tk.Label(schedule_frame, text="Time", font=("Segoe UI", 10, "bold"), bg="white", width=10).grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
            
            for i, day in enumerate(days):
                tk.Label(schedule_frame, text=day, font=("Segoe UI", 10, "bold"), bg="#3498db", fg="white", width=15).grid(row=0, column=i+1, padx=2, pady=5, sticky="nsew")
            
            for i, time_slot in enumerate(time_slots):
                tk.Label(schedule_frame, text=time_slot, font=("Segoe UI", 9), bg="#f0f0f0", width=10).grid(row=i+1, column=0, padx=5, pady=2, sticky="nsew")
                
                for j in range(len(days)):
                    tk.Label(schedule_frame, text="", bg="white", width=15, height=2, relief=tk.GROOVE).grid(row=i+1, column=j+1, padx=2, pady=2, sticky="nsew")
            
            for subject in subjects:
                day = subject[8]  # day
                start_time = subject[9]  # start_time
                
                try:
                    day_index = days.index(day)
                except ValueError:
                    continue  # Skip if day not found
                
                time_index = None
                for i, time_slot in enumerate(time_slots):
                    if time_slot == start_time:
                        time_index = i
                        break
                
                if time_index is not None:
                    subject_frame = tk.Frame(schedule_frame, bg="#e8f6fe", relief=tk.RAISED, bd=1)
                    subject_frame.grid(row=time_index+1, column=day_index+1, padx=2, pady=2, sticky="nsew")
                    
                    subject_code = tk.Label(
                        subject_frame,
                        text=subject[4],  # subject_code
                        font=("Segoe UI", 9, "bold"),
                        bg="#e8f6fe"
                    )
                    subject_code.pack(pady=(5, 0))
                    
                    time_text = f"{subject[9]} - {subject[10]}"  # start_time - end_time
                    time_label = tk.Label(
                        subject_frame,
                        text=time_text,
                        font=("Segoe UI", 8),
                        bg="#e8f6fe"
                    )
                    time_label.pack(pady=(0, 5))
        else:
            no_schedule_label = tk.Label(
                schedule_tab,
                text="No schedule has been assigned to you yet.",
                font=("Segoe UI", 12),
                bg="white"
            )
            no_schedule_label.pack(pady=100)
    
            
    def show_payment_page(self):
        """Show payment information and status"""
        self.student_details = self.get_student_details()

        self.show_frame("payment")

        # Clear previous widgets
        for widget in self.frames["payment"].winfo_children():
            widget.destroy()

        header_frame = tk.Frame(self.frames["payment"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)

        header_label = tk.Label(
            header_frame,
            text="Payment & Fees",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)

        # Student must have enrollment first
        if not self.student_details:
            warn_frame = tk.Frame(self.frames["payment"], bg="white")
            warn_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            tk.Label(
                warn_frame,
                text="Please complete your enrollment before accessing payment.",
                font=("Segoe UI", 14),
                bg="white"
            ).pack(pady=100)

            tk.Button(
                warn_frame,
                text="Go to Enrollment",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            ).pack()

            return

        content_frame = tk.Frame(self.frames["payment"], bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        # Fetch enrollment record
        enrollment = self.db.get_student_enrollment(id)

        if not enrollment:
            tk.Label(
                content_frame,
                text="No enrollment record found. Please complete enrollment first.",
                font=("Segoe UI", 14),
                bg="white"
            ).pack(pady=100)
            return

        enrollment_id, student_id, academic_year, semester, date_enrolled, enroll_status = enrollment

        # === Payment Summary Box ===
        summary_frame = tk.Frame(content_frame, bg="white", bd=0, relief=tk.RIDGE,
                                 highlightbackground="#e0e0e0", highlightthickness=1)
        summary_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            summary_frame,
            text="Payment Summary",
            font=("Segoe UI", 14, "bold"),
            bg="white"
        ).pack(anchor="w", padx=20, pady=(10, 5))

        # Example computation (you can edit later)
        tuition_fee = 15000
        misc_fee = 3000
        total_fee = tuition_fee + misc_fee
        paid_amount = 0
        balance = total_fee - paid_amount

        details = [
            ("Tuition Fee:", f"₱ {tuition_fee:,.2f}"),
            ("Miscellaneous Fee:", f"₱ {misc_fee:,.2f}"),
            ("Total Fees:", f"₱ {total_fee:,.2f}"),
            ("Amount Paid:", f"₱ {paid_amount:,.2f}"),
            ("Remaining Balance:", f"₱ {balance:,.2f}")
        ]

        for label, value in details:
            row = tk.Frame(summary_frame, bg="white")
            row.pack(fill=tk.X, padx=20, pady=2)

            tk.Label(row, text=label, font=("Segoe UI", 11), bg="white").pack(side=tk.LEFT)
            tk.Label(row, text=value, font=("Segoe UI", 11, "bold"), bg="white").pack(side=tk.RIGHT)

        

        tk.Label(
            content_frame,
            text="* Online payment is not yet enabled. Please visit the cashier for actual payment.",
            font=("Segoe UI", 10, "italic"),
            bg="white",
            fg="#7f8c8d"
        ).pack(pady=5)

            
            
            
    
    def show_requirements_page(self):
        """Show requirements submission page"""
        self.student_details = self.get_student_details()
        
        self.show_frame("requirements")
        
        for widget in self.frames["requirements"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["requirements"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Requirements Submission",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        if not self.student_details:
            content_frame = tk.Frame(self.frames["requirements"], bg="white")
            content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            message_label = tk.Label(
                content_frame,
                text="Please complete your enrollment first.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            
            enroll_button = tk.Button(
                content_frame,
                text="Go to Enrollment",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            )
            enroll_button.pack(pady=20)
            
            return
        
        content_frame = tk.Frame(self.frames["requirements"], bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        requirements = self.db.get_student_requirements(id)
        
        if not requirements:
            message_label = tk.Label(
                content_frame,
                text="No requirements found for your student type.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            return
        
        intro_frame = tk.Frame(content_frame, bg="white")
        intro_frame.pack(fill=tk.X, pady=(0, 20))
        
        intro_label = tk.Label(
            intro_frame,
            text="Please submit all required documents to complete your enrollment.",
            font=("Segoe UI", 12),
            bg="white",
            wraplength=700,
            justify=tk.LEFT
        )
        intro_label.pack(anchor="w")
        
        note_label = tk.Label(
            intro_frame,
            text="Note: Documents must be submitted physically to the Registrar's Office. "
                 "Check this page to mark which requirements you have already submitted.",
            font=("Segoe UI", 10, "italic"),
            bg="white",
            fg="#7f8c8d",
            wraplength=700,
            justify=tk.LEFT
        )
        note_label.pack(anchor="w", pady=(10, 0))
        
        status_frame = tk.Frame(intro_frame, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        status_bg = "#e8f8f5" if requirements_complete else "#fef5e7"
        status_fg = "#27ae60" if requirements_complete else "#f39c12"
        status_icon = "✓" if requirements_complete else "⌛"
        
        status_frame.configure(bg=status_bg)
        
        status_label = tk.Label(
            status_frame,
            text=f"{status_icon} Requirements Status: {'Complete' if requirements_complete else 'Incomplete'}",
            font=("Segoe UI", 12, "bold"),
            bg=status_bg,
            fg=status_fg,
            padx=15,
            pady=10
        )
        status_label.pack(anchor="w")
        
        req_frame = tk.Frame(content_frame, bg="white")
        req_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        headers_frame = tk.Frame(req_frame, bg="#3498db")
        headers_frame.pack(fill=tk.X)
        
        tk.Label(headers_frame, text="Requirement", font=("Segoe UI", 11, "bold"), bg="#3498db", fg="white", width=30, anchor="w", padx=10).pack(side=tk.LEFT)
        tk.Label(headers_frame, text="Description", font=("Segoe UI", 11, "bold"), bg="#3498db", fg="white", width=40, anchor="w", padx=10).pack(side=tk.LEFT)
        tk.Label(headers_frame, text="Status", font=("Segoe UI", 11, "bold"), bg="#3498db", fg="white", width=15, anchor="w", padx=10).pack(side=tk.LEFT)
        canvas = tk.Canvas(req_frame, bg="white")
        scrollbar = ttk.Scrollbar(req_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        for i, req in enumerate(requirements):
            req_id, name, desc, req_for, is_submitted, date_submitted = req
            
            row_bg = "#f9f9f9" if i % 2 == 0 else "white"
            
            row_frame = tk.Frame(scrollable_frame, bg=row_bg)
            row_frame.pack(fill=tk.X, pady=1)
            
            tk.Label(row_frame, text=name, font=("Segoe UI", 10), bg=row_bg, width=30, anchor="w", padx=10).pack(side=tk.LEFT)
            
            desc_label = tk.Label(row_frame, text=desc or "No description available", font=("Segoe UI", 10), bg=row_bg, width=40, anchor="w", padx=10)
            desc_label.pack(side=tk.LEFT)
            
            status_frame = tk.Frame(row_frame, bg=row_bg, width=15)
            status_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
            
            if is_submitted:
                status_label = tk.Label(
                    status_frame,
                    text=f"Submitted {date_submitted.strftime('%Y-%m-%d') if date_submitted else ''}",
                    font=("Segoe UI", 10),
                    bg=row_bg,
                    fg="#27ae60"
                )
            else:
                status_label = tk.Label(
                    status_frame,
                    text="Not Submitted",
                    font=("Segoe UI", 10),
                    bg=row_bg,
                    fg="#e74c3c"
                )
            
            status_label.pack(side=tk.LEFT)
            
            if not is_submitted:
                mark_button = tk.Button(
                    row_frame,
                    text="Mark as Submitted",
                    font=("Segoe UI", 10),
                    bg="#3498db",
                    fg="white",
                    command=lambda r_id=req_id: self.mark_requirement_submitted(r_id, id)
                )
                mark_button.pack(side=tk.RIGHT, padx=10)
    
    def mark_requirement_submitted(self, requirement_id, student_id):
        """Mark a requirement as submitted"""
        # Update requirement in database
        success = self.db.update_student_requirement(student_id, requirement_id, True)
        
        if success:
            messagebox.showinfo("Success", "Requirement marked as submitted. Please physically submit this document to the Registrar's Office.")
            
            # Refresh requirements page
            self.show_requirements_page()
        else:
            messagebox.showerror("Error", "Failed to update requirement status.")
    def show_student_form1_page(self):
        """Show Student Form 1 - Certificate of Matriculation style"""
        self.student_details = self.get_student_details()
        
        self.show_frame("student_form1")
        
        # Clear existing widgets
        for widget in self.frames["student_form1"].winfo_children():
            widget.destroy()
        
        # Check if student is enrolled
        if not self.student_details or self.student_details[6] != "Confirmed":
            content_frame = tk.Frame(self.frames["student_form1"], bg="white")
            content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            message_label = tk.Label(
                content_frame,
                text="Your enrollment must be confirmed to view Student Form 1.",
                font=("Segoe UI", 14),
                bg="white"
            )
            message_label.pack(pady=100)
            
            enroll_button = tk.Button(
                content_frame,
                text="Go to Enrollment",
                font=("Segoe UI", 12),
                bg="#3498db",
                fg="white",
                padx=20,
                pady=10,
                command=self.show_enrollment_page
            )
            enroll_button.pack(pady=20)
            
            return
        
        # Create main container with responsive grid
        main_container = tk.Frame(self.frames["student_form1"], bg="white")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Configure grid to be responsive
        main_container.columnconfigure(0, weight=1)
        
        # Get student data
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
        
        # Get additional data
        strand_name = "Not Assigned"
        section_name = "Not Assigned"
        
        if strand_id:
            self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_id,))
            strand = self.cursor.fetchone()
            if strand:
                strand_name = f"{strand[0]} - {strand[1]}"
        
        if section_id:
            self.cursor.execute("SELECT name FROM sections WHERE id=%s", (section_id,))
            section = self.cursor.fetchone()
            if section:
                section_name = section[0]
        
        enrollment = self.db.get_student_enrollment(id)
        
        # Create scrollable canvas
        canvas = tk.Canvas(main_container, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        # Configure scrollable frame to be responsive
        scrollable_frame.columnconfigure(0, weight=1)
        
        def on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
        
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_withtag("all")[0], width=event.width)
        
        canvas.bind("<Configure>", on_canvas_configure)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        main_container.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        
        # ===== HEADER =====
        header_frame = tk.Frame(scrollable_frame, bg="white", bd=2, relief=tk.GROOVE)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 10))
        header_frame.columnconfigure(0, weight=1)
        
        # School Header
        tk.Label(
            header_frame,
            text="Form 1",
            font=("Segoe UI", 16, "bold"),
            bg="white"
        ).pack(pady=(10, 5))
        
        
        # ===== STUDENT INFORMATION =====
        info_frame = tk.Frame(scrollable_frame, bg="white", bd=2, relief=tk.GROOVE)
        info_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        info_frame.columnconfigure(0, weight=1)
        
        tk.Label(
            info_frame,
            text="STUDENT INFORMATION",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            anchor="w",
            padx=10,
            pady=5
        ).pack(fill=tk.X)
        
        info_grid = tk.Frame(info_frame, bg="white")
        info_grid.pack(fill=tk.X, padx=20, pady=15)
        
        # Configure grid columns to expand
        info_grid.columnconfigure(1, weight=1)
        info_grid.columnconfigure(3, weight=1)
        
        student_info = [
            ("Account No:", str(id)),
            ("Student's Name:", self.name.upper()),
            ("Sex:", "Male"),
            ("Type:", student_type.upper()),
            ("Registration No:", lrn or "N/A"),
            ("College:", strand_name),
            ("Program/Course:", strand_name),
            ("Year Level:", "Grade 11" if student_type == "New" else "Grade 12"),
            ("Semester:", "1ST SEMESTER 2025-2026")
        ]
        
        for i, (label, value) in enumerate(student_info):
            row = i // 2
            col = (i % 2) * 2
            
            tk.Label(
                info_grid,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                anchor="e"
            ).grid(row=row, column=col, sticky="e", padx=(0, 5), pady=3)
            
            tk.Label(
                info_grid,
                text=value,
                font=("Segoe UI", 10),
                bg="white",
                anchor="w"
            ).grid(row=row, column=col+1, sticky="w", padx=(0, 20), pady=3)
        
        # ===== SUBJECTS ENROLLED =====
        subjects_frame = tk.Frame(scrollable_frame, bg="white", bd=2, relief=tk.GROOVE)
        subjects_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        subjects_frame.columnconfigure(0, weight=1)
        
        tk.Label(
            subjects_frame,
            text="SUBJECTS ENROLLED",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            anchor="w",
            padx=10,
            pady=5
        ).pack(fill=tk.X)
        
        # Create subjects table with Treeview for better responsiveness
        table_container = tk.Frame(subjects_frame, bg="white")
        table_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create Treeview
        columns = ("No", "Code", "Title", "Description", "Sem/Term", "Time", "Day/Sched", "Room", "Unit")
        
        style = ttk.Style()
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#34495e", foreground="white")
        
        tree = ttk.Treeview(table_container, columns=columns, show="headings", height=10)
        
        # Define column headings and widths
        tree.heading("No", text="No.")
        tree.heading("Code", text="Code")
        tree.heading("Title", text="Title")
        tree.heading("Description", text="Description")
        tree.heading("Sem/Term", text="Sem/Term")
        tree.heading("Time", text="Time")
        tree.heading("Day/Sched", text="Day/Sched")
        tree.heading("Room", text="Room")
        tree.heading("Unit", text="Unit")
        
        tree.column("No", width=40, minwidth=40, stretch=False)
        tree.column("Code", width=100, minwidth=80)
        tree.column("Title", width=150, minwidth=120)
        tree.column("Description", width=300, minwidth=200, stretch=True)
        tree.column("Sem/Term", width=100, minwidth=80)
        tree.column("Time", width=150, minwidth=120)
        tree.column("Day/Sched", width=100, minwidth=80)
        tree.column("Room", width=80, minwidth=60)
        tree.column("Unit", width=60, minwidth=50, stretch=False)
        
        # Add scrollbar
        tree_scroll = ttk.Scrollbar(table_container, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        tree_scroll.grid(row=0, column=1, sticky="ns")
        
        table_container.columnconfigure(0, weight=1)
        table_container.rowconfigure(0, weight=1)
        
        # Get subjects and populate
        total_units = 0
        
        if enrollment:
            enrollment_id = enrollment[0]
            subjects = self.db.get_enrollment_subjects(enrollment_id)
            
            for idx, subject in enumerate(subjects, 1):
                subject_code = subject[4]
                subject_name = subject[5]
                day = subject[8]
                start_time = subject[9]
                end_time = subject[10]
                section = subject[11] if subject[11] else "N/A"
                
                units = 3
                total_units += units
                
                time_str = f"{start_time}-{end_time}"
                
                tree.insert("", tk.END, values=(
                    idx,
                    subject_code,
                    subject_name[:20] + "..." if len(subject_name) > 20 else subject_name,
                    subject_name,
                    "1st Term",
                    time_str,
                    "M-Sa",
                    section[:10],
                    units
                ))
        
        # Total units label
        total_frame = tk.Frame(subjects_frame, bg="#2ecc71")
        total_frame.pack(fill=tk.X, padx=10, pady=(5, 10))
        
        tk.Label(
            total_frame,
            text=f"Total Units Credited: {total_units}",
            font=("Segoe UI", 11, "bold"),
            bg="#2ecc71",
            fg="white",
            anchor="w",
            padx=10,
            pady=8
        ).pack(fill=tk.X)
        
        # ===== ASSESSMENT =====
        assessment_frame = tk.Frame(scrollable_frame, bg="white", bd=2, relief=tk.GROOVE)
        assessment_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 10))
        assessment_frame.columnconfigure(0, weight=1)
        
        tk.Label(
            assessment_frame,
            text="TOTAL ASSESSMENT",
            font=("Segoe UI", 12, "bold"),
            bg="#e74c3c",
            fg="white",
            anchor="w",
            padx=10,
            pady=5
        ).pack(fill=tk.X)
        
        # Assessment details
        assessment_grid = tk.Frame(assessment_frame, bg="white")
        assessment_grid.pack(fill=tk.X, padx=20, pady=15)
        assessment_grid.columnconfigure(0, weight=1)
        assessment_grid.columnconfigure(1, weight=0)
        
        # Sample fees
        fees = [
            ("Tuition Fee", "15,000.00"),
            ("Miscellaneous Fee", "3,000.00"),
            ("Laboratory Fee", "1,500.00"),
            ("Library Fee", "500.00"),
            ("Registration Fee", "300.00"),
            ("ID Fee", "200.00"),
        ]
        
        total = 20500.00
        downpayment = 5000.00
        balance = total - downpayment
        
        for i, (item, amount) in enumerate(fees):
            tk.Label(
                assessment_grid,
                text=item,
                font=("Segoe UI", 10),
                bg="white",
                anchor="w"
            ).grid(row=i, column=0, sticky="w", pady=2)
            
            tk.Label(
                assessment_grid,
                text=f"₱ {amount}",
                font=("Segoe UI", 10),
                bg="white",
                anchor="e"
            ).grid(row=i, column=1, sticky="e", pady=2, padx=(20, 0))
        
        # Separator
        ttk.Separator(assessment_grid, orient="horizontal").grid(
            row=len(fees), column=0, columnspan=2, sticky="ew", pady=8
        )
        
        # Totals
        tk.Label(
            assessment_grid,
            text="GRAND TOTAL",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            anchor="w"
        ).grid(row=len(fees)+1, column=0, sticky="w", pady=2)
        
        tk.Label(
            assessment_grid,
            text=f"₱ {total:,.2f}",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            anchor="e"
        ).grid(row=len(fees)+1, column=1, sticky="e", pady=2, padx=(20, 0))
        
        tk.Label(
            assessment_grid,
            text="Downpayment",
            font=("Segoe UI", 10),
            bg="white",
            anchor="w"
        ).grid(row=len(fees)+2, column=0, sticky="w", pady=2)
        
        tk.Label(
            assessment_grid,
            text=f"₱ {downpayment:,.2f}",
            font=("Segoe UI", 10),
            bg="white",
            anchor="e"
        ).grid(row=len(fees)+2, column=1, sticky="e", pady=2, padx=(20, 0))
        
        tk.Label(
            assessment_grid,
            text="Balance",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#e74c3c",
            anchor="w"
        ).grid(row=len(fees)+3, column=0, sticky="w", pady=2)
        
        tk.Label(
            assessment_grid,
            text=f"₱ {balance:,.2f}",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#e74c3c",
            anchor="e"
        ).grid(row=len(fees)+3, column=1, sticky="e", pady=2, padx=(20, 0))
        
        # ===== FOOTER/SIGNATURE =====
        footer_frame = tk.Frame(scrollable_frame, bg="white")
        footer_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=10)
        footer_frame.columnconfigure(0, weight=1)

        current_date = datetime.datetime.now().strftime("%B %d, %Y")

        tk.Label(
            footer_frame,
            text=f"Date of Enrollment: {current_date}",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(pady=5)

        

        # Print button - centered and visible
        button_container = tk.Frame(footer_frame, bg="white")
        button_container.pack(pady=15)

        print_button = tk.Button(
            button_container,
            text="Print Form",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=30,
            pady=10,
            command=self.generate_student_form1_pdf,
            cursor="hand2"
        )
        print_button.pack()
        
    def generate_student_form1_pdf(self):
        """Generate PDF for Student Form 1"""
        if not self.student_details or self.student_details[6] != "Confirmed":
            messagebox.showerror("Error", "Your enrollment must be confirmed to print Student Form 1.")
            return
        
        # Ask user where to save the PDF
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            initialfile=f"Student_Form1_{self.name.replace(' ', '_')}.pdf"
        )
        
        if not file_path:
            return  # User cancelled
        
        try:
            # Get student data
            (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete) = self.student_details
            
            # Get additional data
            strand_name = "Not Assigned"
            section_name = "Not Assigned"
            
            if strand_id:
                self.cursor.execute("SELECT code, name FROM strands WHERE id=%s", (strand_id,))
                strand = self.cursor.fetchone()
                if strand:
                    strand_name = f"{strand[0]} - {strand[1]}"
            
            if section_id:
                self.cursor.execute("SELECT name FROM sections WHERE id=%s", (section_id,))
                section = self.cursor.fetchone()
                if section:
                    section_name = section[0]
            
            enrollment = self.db.get_student_enrollment(id)
            
            # Create PDF
            doc = SimpleDocTemplate(file_path, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#000000'),
                spaceAfter=6,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            subtitle_style = ParagraphStyle(
                'CustomSubtitle',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#3498db'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            section_header_style = ParagraphStyle(
                'SectionHeader',
                parent=styles['Heading3'],
                fontSize=12,
                textColor=colors.white,
                backColor=colors.HexColor('#3498db'),
                spaceAfter=6,
                spaceBefore=6,
                alignment=TA_LEFT,
                fontName='Helvetica-Bold',
                leftIndent=10
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=10,
                fontName='Helvetica'
            )
            
            # Header
            story.append(Paragraph("Form 1", title_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Student Information Section
            story.append(Paragraph("STUDENT INFORMATION", section_header_style))
            story.append(Spacer(1, 0.1*inch))
            
            student_data = [
                ["Account No:", str(id), "Student's Name:", self.name.upper()],
                ["Sex:", "Male", "Type:", student_type.upper()],
                ["Registration No:", lrn or "N/A", "College:", strand_name],
                ["Program/Course:", strand_name, "Year Level:", "Grade 11" if student_type == "New" else "Grade 12"],
                ["Semester:", "1ST SEMESTER 2025-2026", "", ""]
            ]
            
            student_table = Table(student_data, colWidths=[1.2*inch, 2*inch, 1.2*inch, 2*inch])
            student_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            story.append(student_table)
            story.append(Spacer(1, 0.2*inch))
            
            # Subjects Enrolled Section
            story.append(Paragraph("SUBJECTS ENROLLED", section_header_style))
            story.append(Spacer(1, 0.1*inch))
            
            # Subject table headers
            subject_headers = [["No.", "Code", "Title", "Description", "Sem/Term", "Time", "Day", "Room", "Unit"]]
            
            # Get subjects
            total_units = 0
            if enrollment:
                enrollment_id = enrollment[0]
                subjects = self.db.get_enrollment_subjects(enrollment_id)
                
                for idx, subject in enumerate(subjects, 1):
                    subject_code = subject[4]
                    subject_name = subject[5]
                    day = subject[8]
                    start_time = subject[9]
                    end_time = subject[10]
                    section = subject[11] if subject[11] else "N/A"
                    
                    units = 3
                    total_units += units
                    
                    time_str = f"{start_time}-{end_time}"
                    
                    subject_headers.append([
                        str(idx),
                        subject_code,
                        subject_name[:15] + "..." if len(subject_name) > 15 else subject_name,
                        subject_name,
                        "1st Term",
                        time_str,
                        "M-Sa",
                        section[:8],
                        str(units)
                    ])
            
            subject_table = Table(subject_headers, colWidths=[0.3*inch, 0.7*inch, 1*inch, 2*inch, 0.7*inch, 1*inch, 0.5*inch, 0.5*inch, 0.4*inch])
            subject_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')])
            ]))
            
            story.append(subject_table)
            story.append(Spacer(1, 0.1*inch))
            
            # Total Units
            total_units_data = [[f"Total Units Credited: {total_units}"]]
            total_units_table = Table(total_units_data, colWidths=[7.1*inch])
            total_units_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#2ecc71')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8)
            ]))
            
            story.append(total_units_table)
            story.append(Spacer(1, 0.2*inch))
            
            # Assessment Section
            story.append(Paragraph("TOTAL ASSESSMENT", section_header_style))
            story.append(Spacer(1, 0.1*inch))

            # Simple list format - no table styling
            fees_data = [
                ["Tuition Fee", "₱ 15,000.00"],
                ["Miscellaneous Fee", "₱ 3,000.00"],
                ["Laboratory Fee", "₱ 1,500.00"],
                ["Library Fee", "₱ 500.00"],
                ["Registration Fee", "₱ 300.00"],
                ["ID Fee", "₱ 200.00"],
                ["", ""],
                ["GRAND TOTAL", "₱ 20,500.00"],
                ["Less: Downpayment", "₱ 5,000.00"],
                ["", ""],
                ["Balance", "₱ 15,500.00"]
            ]

            assessment_table = Table(fees_data, colWidths=[5.5*inch, 1.5*inch])
            assessment_table.setStyle(TableStyle([
                # Basic alignment
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                
                # Font settings - all normal
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                
                # Make GRAND TOTAL and Balance bold
                ('FONTNAME', (0, 7), (-1, 7), 'Helvetica-Bold'),
                ('FONTNAME', (0, 10), (-1, 10), 'Helvetica-Bold'),
                
                # Make Balance red
                ('TEXTCOLOR', (0, 10), (-1, 10), colors.HexColor('#e74c3c')),
                
                # Add line above GRAND TOTAL
                ('LINEABOVE', (0, 7), (-1, 7), 1, colors.black),
                
                # Padding
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                
                # No grid, no background colors
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))

            story.append(assessment_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Footer
            current_date = datetime.datetime.now().strftime("%B %d, %Y")
            story.append(Paragraph(footer_text, normal_style))
            
            # Build PDF
            doc.build(story)
            
            messagebox.showinfo("Success", f"Student Form 1 has been saved successfully!\n\nLocation: {file_path}")
            
            # Ask if user wants to open the PDF
            if messagebox.askyesno("Open PDF", "Would you like to open the PDF now?"):
                import os
                os.startfile(file_path)  # Windows
                # For Mac: os.system(f'open "{file_path}"')
                # For Linux: os.system(f'xdg-open "{file_path}"')
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF:\n{str(e)}")    
    
    def logout(self):
        """Log out and return to login screen"""
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            # Close the dashboard window
            self.root.destroy()
            
            # Show the login window again
            login_root = tk.Tk()
            from login import LoginWindow
            login_window = LoginWindow(login_root)
            login_root.mainloop()