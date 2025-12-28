import tkinter as tk
from tkinter import ttk, messagebox, font
import datetime
from database import Database
import csv
from tkinter import filedialog
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

class EmployeeDashboard:
    def __init__(self, root, user):
        """Initialize the employee dashboard"""
        self.root = root
        self.user = user
        self.db = Database()
        
        self.user_id, self.username, _, self.role, self.name, self.email, _ = user
        
        self.root.title(f"SHS Enrollment System - Employee: {self.name}")
        self.root.geometry("1000x650")
        self.root.minsize(800, 600)
        
        self.center_window()
        self.create_layout()
        self.show_dashboard_page()
    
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
            ("Process Enrollees", self.show_process_enrollees_page),
            ("Student Records", self.show_student_records_page),
            ("Requirements", self.show_requirements_page),
            ("Reports", self.show_reports_page)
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
        self.frames["process_enrollees"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["student_records"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["requirements"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["reports"] = tk.Frame(self.content_area, bg="#f5f7fa")
    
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
        """Show the dashboard page with statistics"""
        self.show_frame("dashboard")
        
        for widget in self.frames["dashboard"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["dashboard"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Employee Dashboard",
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
        
        stats = self.db.get_enrollment_stats()
        
        content_frame = tk.Frame(self.frames["dashboard"], bg="#f5f7fa")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        
        self.create_stat_card(content_frame, 0, 0, "Total Enrollees", 
                             stats.get("total_enrollees", 0), "#3498db")
        pending = stats.get("by_status", {}).get("Pending", 0)
        confirmed = stats.get("by_status", {}).get("Confirmed", 0)
        
        self.create_stat_card(content_frame, 0, 1, "Pending Enrollees", pending, "#f39c12")
        self.create_stat_card(content_frame, 1, 0, "Confirmed Enrollees", confirmed, "#2ecc71")
        
        new_students = stats.get("by_type", {}).get("New", 0)
        old_students = stats.get("by_type", {}).get("Old", 0)
        
        self.create_stat_card(content_frame, 1, 1, "New Students", new_students, "#9b59b6")
        
        tasks_frame = tk.Frame(self.frames["dashboard"], bg="white", bd=0, relief=tk.GROOVE, highlightbackground="#e0e0e0", highlightthickness=1)
        tasks_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tasks_header = tk.Label(
            tasks_frame,
            text="Pending Tasks",
            font=("Segoe UI", 13, "bold"),
            bg="white"
        )
        tasks_header.pack(pady=10)
        
        tasks = [
            ("Pending enrollees to process", pending, self.show_process_enrollees_page),
            ("Update student requirements", 8, self.show_requirements_page),
            ("Generate monthly report", 1, self.show_reports_page)
        ]
        
        for task_text, count, command in tasks:
            task_frame = tk.Frame(tasks_frame, bg="white")
            task_frame.pack(fill=tk.X, padx=20, pady=5)
            
            task_label = tk.Label(
                task_frame,
                text=task_text,
                font=("Segoe UI", 11),
                bg="white",
                anchor="w"
            )
            task_label.pack(side=tk.LEFT)
            
            count_label = tk.Label(
                task_frame,
                text=str(count),
                font=("Segoe UI", 11, "bold"),
                bg="white",
                fg="#e74c3c" if count > 0 else "#2ecc71"
            )
            count_label.pack(side=tk.RIGHT)
            
            for widget in [task_frame, task_label, count_label]:
                widget.bind("<Button-1>", lambda e, cmd=command: cmd())
                widget.bind("<Enter>", lambda e, widget=task_frame: widget.configure(bg="#f0f0f0"))
                widget.bind("<Leave>", lambda e, widget=task_frame: widget.configure(bg="white"))
    
    def create_stat_card(self, parent, row, col, title, value, color):
        """Create a statistics card"""
        card = tk.Frame(parent, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        header = tk.Frame(card, bg=color, height=5)
        header.pack(fill=tk.X)
        
        title_label = tk.Label(
            card,
            text=title,
            font=("Segoe UI", 13),
            bg="white"
        )
        title_label.pack(pady=(15, 5))
        
        value_label = tk.Label(
            card,
            text=str(value),
            font=("Segoe UI", 24, "bold"),
            bg="white"
        )
        value_label.pack(pady=(5, 15))
    
    def show_process_enrollees_page(self):
        """Show page for processing enrollment applications"""
        self.show_frame("process_enrollees")
        
        for widget in self.frames["process_enrollees"].winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.frames["process_enrollees"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Process Enrollees",
            font=("Segoe UI", 18, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        refresh_button = tk.Button(
            header_frame,
            text="Refresh",
            font=("Segoe UI", 10),
            bg="#3498db",
            fg="white",
            command=self.show_process_enrollees_page
        )
        refresh_button.pack(side=tk.RIGHT)
        
        filter_frame = tk.Frame(self.frames["process_enrollees"], bg="#f5f7fa")
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(filter_frame, text="Status:", font=("Segoe UI", 10), bg="#f5f7fa").pack(side=tk.LEFT, padx=(0, 5))
        
        status_var = tk.StringVar(value="Pending")
        status_options = ["All", "Pending", "Confirmed", "Rejected"]
        status_menu = ttk.Combobox(filter_frame, textvariable=status_var, values=status_options, width=10)
        status_menu.pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(filter_frame, text="Student Type:", font=("Segoe UI", 10), bg="#f5f7fa").pack(side=tk.LEFT, padx=(0, 5))
        
        type_var = tk.StringVar(value="All")
        type_options = ["All", "New", "Old"]
        type_menu = ttk.Combobox(filter_frame, textvariable=type_var, values=type_options, width=10)
        type_menu.pack(side=tk.LEFT)
        
        apply_button = tk.Button(
            filter_frame,
            text="Apply Filter",
            font=("Segoe UI", 10),
            bg="#3498db",
            fg="white",
            command=lambda: self.filter_enrollees(status_var.get(), None, type_var.get(), enrollees_tree)
        )
        apply_button.pack(side=tk.RIGHT)
        
        table_frame = tk.Frame(self.frames["process_enrollees"], bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ("ID", "Name", "Student Type", "Strand", "Requirements", "Action")
        enrollees_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        for col in columns:
            enrollees_tree.heading(col, text=col)
            enrollees_tree.column(col, width=100 if col not in ["Name", "Action"] else 150)
        
        style = ttk.Style()
        style.configure("Treeview", font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=enrollees_tree.yview)
        enrollees_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        enrollees_tree.pack(fill=tk.BOTH, expand=True)
        
        self.load_enrollees_for_processing(enrollees_tree, status_var.get())
        
        enrollees_tree.bind("<ButtonRelease-1>", lambda event: self.handle_process_action_click(event, enrollees_tree))
    
    def load_enrollees_for_processing(self, tree_view, status=None):
        """Load enrollees into the processing treeview"""
        # Clear existing data
        for i in tree_view.get_children():
            tree_view.delete(i)
        
        # Get enrollees based on status
        if status and status != "All":
            enrollees = self.db.get_all_enrollees(status)
        else:
            enrollees = self.db.get_all_enrollees()
        
        # Add data to treeview
        for enrollee in enrollees:
            # Extract required data from enrollee record
            (id, user_id, student_type, lrn, strand_id, section_id, status, 
             requirements_complete, name, username, strand_code, section_name) = enrollee
            
            tree_view.insert("", tk.END, values=(
                id, name, student_type, 
                strand_code or "Not Assigned", 
                "Complete" if requirements_complete else "Incomplete",
                "Process | View"
            ))
    
    def filter_enrollees(self, status, strand, student_type, tree_view):
        """Apply filters to enrollees list"""
        # Convert "All" to None for database query
        status_filter = None if status == "All" else status
        
        # Load data with filters
        self.load_enrollees_for_processing(tree_view, status_filter)
    
    def handle_process_action_click(self, event, tree_view):
        """Handle click on the Action column in process enrollees page"""
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        
        column = tree_view.identify_column(event.x)
        if column != "#6":  # Action column
            return
        
        item = tree_view.identify_row(event.y)
        if not item:
            return
        
        # Get enrollee ID
        enrollee_id = tree_view.item(item, "values")[0]
        
        # Get the relative x position for determining which action was clicked
        cell_box = tree_view.bbox(item, "#6")
        if not cell_box:
            return
        
        relative_x = event.x - cell_box[0]
        
        # Check which action was clicked (approximate positions)
        if relative_x < 60:  # Process
            self.process_enrollee(enrollee_id, tree_view)
        else:  # View
            self.view_enrollee_details(enrollee_id)
    
    def process_enrollee(self, enrollee_id, tree_view):
        """Process an enrollee application"""
        # Find enrollee
        enrollee = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        
        if not enrollee:
            messagebox.showerror("Error", "Enrollee not found.")
            return
        
        # Unpack enrollee details
        (id, user_id, student_type, lrn, strand_id, section_id, status, 
         requirements_complete, name, username, strand_code, section_name) = enrollee
        
        # Create process window
        process_window = tk.Toplevel(self.root)
        process_window.title("Process Enrollment Application")
        process_window.geometry("500x500")
        process_window.minsize(500, 500)
        
        # Center window
        screen_width = process_window.winfo_screenwidth()
        screen_height = process_window.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 500) // 2
        process_window.geometry(f"500x500+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(process_window, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_label = tk.Label(
            main_frame,
            text="Process Enrollment Application",
            font=("Arial", 14, "bold"),
            bg="white"
        )
        header_label.pack(pady=10)
        
        # Student info
        info_frame = tk.Frame(main_frame, bg="white")
        info_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(info_frame, text=f"Student: {name}", font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Student Type: {student_type}", font=("Arial", 11), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"LRN: {lrn or 'Not provided'}", font=("Arial", 11), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Strand: {strand_code or 'Not Assigned'}", font=("Arial", 11), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Section: {section_name or 'Not Assigned'}", font=("Arial", 11), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Status: {status}", font=("Arial", 11), bg="white").pack(anchor="w")
        tk.Label(
            info_frame, 
            text=f"Requirements: {'Complete' if requirements_complete else 'Incomplete'}", 
            font=("Arial", 11), 
            bg="white"
        ).pack(anchor="w")
        
        # Requirements frame
        req_frame = tk.Frame(main_frame, bg="white", bd=1, relief=tk.GROOVE)
        req_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        req_header = tk.Label(
            req_frame,
            text="Requirements",
            font=("Arial", 12, "bold"),
            bg="white"
        )
        req_header.pack(pady=5)
        
        # Requirements list
        req_list_frame = tk.Frame(req_frame, bg="white")
        req_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Get requirements
        requirements = self.db.get_student_requirements(id)
        
        # Create requirements list
        for req in requirements:
            req_id, name, desc, req_for, is_submitted, date_submitted = req
            
            req_item_frame = tk.Frame(req_list_frame, bg="white")
            req_item_frame.pack(fill=tk.X, pady=2)
            
            req_status = tk.Label(
                req_item_frame,
                text="✓" if is_submitted else "✗",
                font=("Arial", 11, "bold"),
                fg="#2ecc71" if is_submitted else "#e74c3c",
                bg="white"
            )
            req_status.pack(side=tk.LEFT, padx=(0, 10))
            
            req_name = tk.Label(
                req_item_frame,
                text=name,
                font=("Arial", 11),
                bg="white",
                anchor="w"
            )
            req_name.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # If not submitted, add a button to mark as submitted
            if not is_submitted:
                mark_button = tk.Button(
                    req_item_frame,
                    text="Mark as Submitted",
                    font=("Arial", 9),
                    bg="#3498db",
                    fg="white",
                    command=lambda r_id=req_id: self.mark_requirement_submitted(r_id, id, req_item_frame)
                )
                mark_button.pack(side=tk.RIGHT)
        
        # Actions frame
        actions_frame = tk.Frame(main_frame, bg="white")
        actions_frame.pack(fill=tk.X, pady=10)
        
        # Decision buttons
        reject_button = tk.Button(
            actions_frame,
            text="Reject Application",
            font=("Arial", 11),
            bg="#e74c3c",
            fg="white",
            command=lambda: self.update_enrollee_status(id, "Rejected", process_window, tree_view)
        )
        reject_button.pack(side=tk.LEFT, padx=(0, 10))
        
        confirm_button = tk.Button(
            actions_frame,
            text="Confirm Enrollment",
            font=("Arial", 11),
            bg="#2ecc71",
            fg="white",
            command=lambda: self.update_enrollee_status(id, "Confirmed", process_window, tree_view)
        )
        confirm_button.pack(side=tk.RIGHT)
        
        # If requirements are incomplete, disable confirm button
        if not requirements_complete:
            confirm_button.configure(state="disabled")
            tk.Label(
                actions_frame,
                text="Cannot confirm until all requirements are submitted",
                font=("Arial", 9, "italic"),
                fg="#e74c3c",
                bg="white"
            ).pack(side=tk.BOTTOM, pady=(5, 0))
    
    def mark_requirement_submitted(self, requirement_id, student_id, frame_widget):
        """Mark a requirement as submitted"""
        # Update requirement in database
        success = self.db.update_student_requirement(student_id, requirement_id, True)
        
        if success:
            # Update the UI
            for widget in frame_widget.winfo_children():
                widget.destroy()
            
            req_status = tk.Label(
                frame_widget,
                text="✓",
                font=("Arial", 11, "bold"),
                fg="#2ecc71",
                bg="white"
            )
            req_status.pack(side=tk.LEFT, padx=(0, 10))
            
            # Get requirement name
            requirements = self.db.get_student_requirements(student_id)
            req_name = "Requirement"
            for req in requirements:
                if req[0] == requirement_id:
                    req_name = req[1]
                    break
            
            req_name_label = tk.Label(
                frame_widget,
                text=req_name,
                font=("Arial", 11),
                bg="white",
                anchor="w"
            )
            req_name_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Add submitted date
            date_label = tk.Label(
                frame_widget,
                text=f"Submitted: {datetime.datetime.now().strftime('%Y-%m-%d')}",
                font=("Arial", 9, "italic"),
                bg="white"
            )
            date_label.pack(side=tk.RIGHT)
            
            # If all requirements are now complete, update the window
            check_complete = self.db.get_student_requirements(student_id)
            all_complete = True
            for req in check_complete:
                if not req[4]:  # is_submitted
                    all_complete = False
                    break
            
            if all_complete:
                # Find the process window
                process_window = None
                for window in self.root.winfo_children():
                    if isinstance(window, tk.Toplevel) and window.winfo_exists():
                        if "Process Enrollment Application" in window.title():
                            process_window = window
                            break
                
                if process_window:
                    # Find and enable the confirm button
                    for widget in process_window.winfo_children()[0].winfo_children():
                        if isinstance(widget, tk.Frame) and widget.winfo_children():
                            for child in widget.winfo_children():
                                if isinstance(child, tk.Button) and "Confirm Enrollment" in child["text"]:
                                    child.configure(state="normal")
                                    break
        else:
            messagebox.showerror("Error", "Failed to update requirement status.")
    
    def update_enrollee_status(self, student_id, status, window, tree_view):
        """Update the status of an enrollee"""
        # Update status in database
        self.db.update_student_status(student_id, status)
        
        # Show success message
        messagebox.showinfo("Success", f"Student status updated to {status}.")
        
        # Close the process window
        window.destroy()
        
        # Refresh the enrollees list
        self.load_enrollees_for_processing(tree_view, "Pending")
    
    def view_enrollee_details(self, enrollee_id):
        """View detailed information for a selected enrollee"""
        # Find enrollee
        enrollee = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        
        if not enrollee:
            messagebox.showerror("Error", "Enrollee details not found.")
            return
        
        # Unpack enrollee details
        (id, user_id, student_type, lrn, strand_id, section_id, status, 
         requirements_complete, name, username, strand_code, section_name) = enrollee
        
        # Create detail window
        detail_window = tk.Toplevel(self.root)
        detail_window.title("Enrollee Details")
        detail_window.geometry("700x500")
        detail_window.minsize(700, 500)
        
        # Center window
        screen_width = detail_window.winfo_screenwidth()
        screen_height = detail_window.winfo_screenheight()
        x = (screen_width - 700) // 2
        y = (screen_height - 500) // 2
        detail_window.geometry(f"700x500+{x}+{y}")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(detail_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Tab 1: Basic Information
        basic_tab = tk.Frame(notebook, bg="white")
        notebook.add(basic_tab, text="Basic Information")
        
        basic_frame = tk.Frame(basic_tab, bg="white")
        basic_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Add fields with values
        field_font = ("Arial", 11)
        value_font = ("Arial", 11, "bold")
        
        fields = [
            ("Student ID:", str(id)),
            ("Name:", name),
            ("Username:", username),
            ("Student Type:", student_type),
            ("LRN:", lrn or "Not provided"),
            ("Strand:", strand_code or "Not Assigned"),
            ("Section:", section_name or "Not Assigned"),
            ("Status:", status),
            ("Requirements Complete:", "Yes" if requirements_complete else "No")
        ]
        
        for i, (field, value) in enumerate(fields):
            tk.Label(basic_frame, text=field, font=field_font, bg="white", anchor="e").grid(
                row=i, column=0, padx=(0, 10), pady=5, sticky="e"
            )
            tk.Label(basic_frame, text=value, font=value_font, bg="white", anchor="w").grid(
                row=i, column=1, padx=0, pady=5, sticky="w"
            )
        
        # Tab 2: Requirements
        req_tab = tk.Frame(notebook, bg="white")
        notebook.add(req_tab, text="Requirements")
        
        req_frame = tk.Frame(req_tab, bg="white")
        req_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Get requirements
        requirements = self.db.get_student_requirements(id)
        
        # Create requirements list
        req_columns = ("Requirement", "Description", "Submitted", "Date Submitted")
        req_tree = ttk.Treeview(req_frame, columns=req_columns, show="headings")
        
        for col in req_columns:
            req_tree.heading(col, text=col)
            req_tree.column(col, width=150)
        
        req_tree.pack(fill=tk.BOTH, expand=True)
        
        # Add requirements data
        for req in requirements:
            req_id, name, desc, req_for, is_submitted, date_submitted = req
            req_tree.insert("", tk.END, values=(
                name, 
                desc, 
                "Yes" if is_submitted else "No",
                date_submitted or "N/A"
            ))
        
        # Tab 3: Subjects and Schedule
        subjects_tab = tk.Frame(notebook, bg="white")
        notebook.add(subjects_tab, text="Subjects & Schedule")
        
        subjects_frame = tk.Frame(subjects_tab, bg="white")
        subjects_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Get enrollment and subjects
        enrollment = self.db.get_student_enrollment(id)
        
        if enrollment:
            enrollment_id = enrollment[0]
            subjects = self.db.get_enrollment_subjects(enrollment_id)
            
            # Create subjects list
            sub_columns = ("Subject Code", "Subject Name", "Day", "Start Time", "End Time", "Section")
            sub_tree = ttk.Treeview(subjects_frame, columns=sub_columns, show="headings")
            
            for col in sub_columns:
                sub_tree.heading(col, text=col)
                sub_tree.column(col, width=100)
            
            sub_tree.pack(fill=tk.BOTH, expand=True)
            
            # Add subjects data
            for sub in subjects:
                sub_tree.insert("", tk.END, values=(
                    sub[13],  # subject_code
                    sub[12],  # subject_name
                    sub[14],  # day
                    sub[15],  # start_time
                    sub[16],  # end_time
                    sub[17]   # section_name
                ))
        else:
            no_data_label = tk.Label(
                subjects_frame, 
                text="No enrollment or subjects data available.",
                font=("Arial", 12),
                bg="white"
            )
            no_data_label.pack(pady=50)
        
        # Close button
        button_frame = tk.Frame(detail_window, bg="#ecf0f1", height=50)
        button_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=20)
        
        close_button = tk.Button(
            button_frame,
            text="Close",
            font=("Arial", 10),
            bg="#7f8c8d",
            fg="white",
            command=detail_window.destroy
        )
        close_button.pack(side=tk.RIGHT)
    
    def show_student_records_page(self):
        """Show student records page"""
        self.show_frame("student_records")
        
        # Clear existing widgets
        for widget in self.frames["student_records"].winfo_children():
            widget.destroy()
        
        # Page header
        header_frame = tk.Frame(self.frames["student_records"], bg="#ecf0f1", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Student Records",
            font=("Arial", 16, "bold"),
            bg="#ecf0f1"
        )
        header_label.pack(side=tk.LEFT)
        
        # Refresh button
        refresh_button = tk.Button(
            header_frame,
            text="Refresh",
            font=("Arial", 10),
            bg="#3498db",
            fg="white",
            command=self.show_student_records_page
        )
        refresh_button.pack(side=tk.RIGHT)
        
        # Export button
        export_button = tk.Button(
            header_frame,
            text="Export to PDF",
            font=("Arial", 10),
            bg="#27ae60",
            fg="white",
            command=lambda: self.export_students_to_pdf()
        )
        export_button.pack(side=tk.RIGHT, padx=10)
        
        # Search area
        search_frame = tk.Frame(self.frames["student_records"], bg="#ecf0f1")
        search_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(search_frame, text="Search:", bg="#ecf0f1").pack(side=tk.LEFT, padx=(0, 5))
        
        search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        search_entry.pack(side=tk.LEFT)
        
        search_button = tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 10),
            bg="#3498db",
            fg="white",
            command=lambda: self.search_students(search_entry.get(), students_tree)
        )
        search_button.pack(side=tk.LEFT, padx=10)
        
        # Filter options
        filter_frame = tk.Frame(self.frames["student_records"], bg="#ecf0f1")
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Status filter
        tk.Label(filter_frame, text="Status:", bg="#ecf0f1").pack(side=tk.LEFT, padx=(0, 5))
        
        status_var = tk.StringVar(value="All")
        status_options = ["All", "Pending", "Confirmed", "Rejected"]
        status_menu = ttk.Combobox(filter_frame, textvariable=status_var, values=status_options, width=10)
        status_menu.pack(side=tk.LEFT, padx=(0, 20))
        
        # Strand filter
        tk.Label(filter_frame, text="Strand:", bg="#ecf0f1").pack(side=tk.LEFT, padx=(0, 5))
        
        # Get all strands
        strands = self.db.get_all_strands()
        strand_options = ["All"] + [strand[1] for strand in strands]  # strand[1] is the name
        
        strand_var = tk.StringVar(value="All")
        strand_menu = ttk.Combobox(filter_frame, textvariable=strand_var, values=strand_options, width=20)
        strand_menu.pack(side=tk.LEFT, padx=(0, 20))
        
        # Apply filter button
        apply_button = tk.Button(
            filter_frame,
            text="Apply Filter",
            font=("Arial", 10),
            bg="#3498db",
            fg="white",
            command=lambda: self.filter_students(status_var.get(), strand_var.get(), students_tree)
        )
        apply_button.pack(side=tk.RIGHT)
        
        # Table area
        table_frame = tk.Frame(self.frames["student_records"], bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ("ID", "Name", "Student Type", "LRN", "Strand", "Section", "Status")
        students_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Set column headings
        for col in columns:
            students_tree.heading(col, text=col)
            # Set column width
            students_tree.column(col, width=100 if col != "Name" else 150)
        
        # Add vertical scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=students_tree.yview)
        students_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        students_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load student data
        self.load_student_data(students_tree)
        
        # Bind double-click to view student details
        students_tree.bind("<Double-1>", lambda event: self.view_student_details(students_tree))
    
    def load_student_data(self, tree_view, status=None, strand=None):
        """Load student data into the treeview"""
        # Clear existing data
        for i in tree_view.get_children():
            tree_view.delete(i)
        
        # Get all enrollees (with optional status filter)
        enrollees = self.db.get_all_enrollees(status)
        
        # Filter by strand if specified
        filtered_enrollees = []
        for enrollee in enrollees:
            # Apply strand filter if needed
            if strand and strand != "All":
                # Get strand name for comparison
                strand_id = enrollee[7]  # strand_id in student_details
                if strand_id:
                    strand_record = self.db.get_strand_by_id(strand_id)
                    if strand_record and strand_record[2] != strand:  # strand_record[2] is name
                        continue
                else:
                    continue
            
            filtered_enrollees.append(enrollee)
        
        # Add data to treeview
        for enrollee in filtered_enrollees:
            # Extract required data from enrollee record
            (id, user_id, student_type, lrn, strand_id, section_id, status, 
             requirements_complete, name, username, strand_code, section_name) = enrollee
            
            tree_view.insert("", tk.END, values=(
                id, name, student_type, lrn or "Not provided", 
                strand_code or "Not Assigned", section_name or "Not Assigned", status
            ))
    
    def search_students(self, search_term, tree_view):
        """Search for students by name or LRN"""
        if not search_term:
            self.load_student_data(tree_view)
            return
        
        # Clear existing data
        for i in tree_view.get_children():
            tree_view.delete(i)
        
        # Get all enrollees
        enrollees = self.db.get_all_enrollees()
        
        # Filter by search term
        filtered_enrollees = []
        for enrollee in enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, 
             requirements_complete, name, username, strand_code, section_name) = enrollee
            
            # Check if search term is in name or LRN
            if (search_term.lower() in name.lower() or 
                (lrn and search_term.lower() in lrn.lower())):
                filtered_enrollees.append(enrollee)
        
        # Add filtered data to treeview
        for enrollee in filtered_enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, 
             requirements_complete, name, username, strand_code, section_name) = enrollee
            
            tree_view.insert("", tk.END, values=(
                id, name, student_type, lrn or "Not provided", 
                strand_code or "Not Assigned", section_name or "Not Assigned", status
            ))
    
    def filter_students(self, status, strand, tree_view):
        """Apply filters to student records"""
        # Convert "All" to None for database query
        status_filter = None if status == "All" else status
        
        # Load data with filters
        self.load_student_data(tree_view, status_filter, strand)
        
    def show_reports_page(self):
        """Show the reports page"""
        self.show_frame("reports")
        
        # Clear existing widgets
        for widget in self.frames["reports"].winfo_children():
            widget.destroy()
        
        # Page header
        header_frame = tk.Frame(self.frames["reports"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Reports",
            font=("Segoe UI", 16, "bold"),
            bg="#f5f7fa"
        )
        header_label.pack(side=tk.LEFT)
        
        # Reports selection frame
        selection_frame = tk.Frame(self.frames["reports"], bg="#f5f7fa")
        selection_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(selection_frame, text="Select Report:", font=("Segoe UI", 11), bg="#f5f7fa").pack(side=tk.LEFT, padx=(0, 10))
        
        report_options = [
            "Enrollment Statistics",
            "Enrollees by Strand",
            "Requirements Status"
        ]
        
        report_var = tk.StringVar(value=report_options[0])
        report_dropdown = ttk.Combobox(selection_frame, textvariable=report_var, values=report_options, width=30)
        report_dropdown.pack(side=tk.LEFT)
        
        generate_button = tk.Button(
            selection_frame,
            text="Generate Report",
            font=("Segoe UI", 10),
            bg="#3498db",
            fg="white",
            command=lambda: self.generate_report(report_var.get(), report_frame)
        )
        generate_button.pack(side=tk.LEFT, padx=10)
        
        export_button = tk.Button(
            selection_frame,
            text="Export to PDF",
            font=("Segoe UI", 10),
            bg="#27ae60",
            fg="white",
            command=lambda: self.export_report_to_pdf(report_var.get())
        )
        export_button.pack(side=tk.LEFT)
        
        # Report content frame
        report_frame = tk.Frame(self.frames["reports"], bg="white")
        report_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Show default report
        self.generate_report(report_options[0], report_frame)
    
    def export_students_to_pdf(self):
        """Export student records to PDF file"""
        # Get all enrollees
        enrollees = self.db.get_all_enrollees()
        
        if not enrollees:
            messagebox.showinfo("Export", "No data to export.")
            return
        
        # Ask for save location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save Student Records"
        )
        
        if not file_path:
            return  # User cancelled
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
            
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            normal_style = styles['Normal']
            
            # Add title
            title = Paragraph("<b>Student Records</b>", title_style)
            elements.append(title)
            
            # Add generation date
            date_text = f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            date_para = Paragraph(date_text, normal_style)
            elements.append(date_para)
            elements.append(Spacer(1, 20))
            
            # Add school header
            school_header = Paragraph(
                "<b>SHS Enrollment System</b><br/>Complete Student Records List",
                ParagraphStyle('Center', parent=normal_style, alignment=TA_CENTER, fontSize=10)
            )
            elements.append(school_header)
            elements.append(Spacer(1, 30))
            
            # Create table data
            table_data = [['ID', 'Name', 'Type', 'LRN', 'Strand', 'Section', 'Status']]
            
            for enrollee in enrollees:
                (id, user_id, student_type, lrn, strand_id, section_id, status, 
                requirements_complete, name, username, strand_code, section_name) = enrollee
                
                table_data.append([
                    str(id),
                    name[:20] if len(name) > 20 else name,  # Truncate long names
                    student_type,
                    lrn[:12] if lrn else "N/A",
                    strand_code[:8] if strand_code else "N/A",
                    section_name[:10] if section_name else "N/A",
                    status
                ])
            
            # Create table
            table = Table(table_data, colWidths=[0.5*inch, 1.5*inch, 0.8*inch, 1*inch, 0.8*inch, 1*inch, 0.9*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))
            elements.append(table)
            
            # Add footer
            elements.append(Spacer(1, 20))
            footer_text = f"Total Students: {len(enrollees)}"
            footer = Paragraph(
                footer_text,
                ParagraphStyle('Footer', parent=normal_style, alignment=TA_CENTER, fontSize=10, textColor=colors.grey)
            )
            elements.append(footer)
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Export Successful", f"Student records exported to {file_path}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def view_student_details(self, tree_view):
        """View detailed information for a selected student"""
        # Get selected item
        selection = tree_view.selection()
        if not selection:
            return
        
        # Get student ID
        student_id = tree_view.item(selection[0], "values")[0]
        
        # Use the existing view_enrollee_details function
        self.view_enrollee_details(student_id)
    
    def show_requirements_page(self):
        """Show requirements management page"""
        self.show_frame("requirements")
        
        # Clear existing widgets
        for widget in self.frames["requirements"].winfo_children():
            widget.destroy()
        
        # Page header
        header_frame = tk.Frame(self.frames["requirements"], bg="#ecf0f1", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        
        header_label = tk.Label(
            header_frame,
            text="Requirements Management",
            font=("Arial", 16, "bold"),
            bg="#ecf0f1"
        )
        header_label.pack(side=tk.LEFT)
        
        # Tab control
        tab_control = ttk.Notebook(self.frames["requirements"])
        tab_control.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Tab 1: View Requirements
        view_tab = tk.Frame(tab_control, bg="#ecf0f1")
        tab_control.add(view_tab, text="View Requirements")
        
        # Tab 2: Check Student Requirements
        check_tab = tk.Frame(tab_control, bg="#ecf0f1")
        tab_control.add(check_tab, text="Check Student Requirements")
        
        # Configure View Requirements tab
        self.configure_view_requirements_tab(view_tab)
        
        # Configure Check Student Requirements tab
        self.configure_check_requirements_tab(check_tab)
    
    def configure_view_requirements_tab(self, tab_frame):
        """Configure the View Requirements tab"""
        # Get all requirements
        requirements = self.db.get_all_requirements()
        
        # Create table for requirements
        columns = ("ID", "Name", "Description", "Required For")
        req_tree = ttk.Treeview(tab_frame, columns=columns, show="headings")
        
        # Set column headings
        for col in columns:
            req_tree.heading(col, text=col)
            # Set column width
            req_tree.column(col, width=100 if col == "ID" else 150)
        
        # Add vertical scrollbar
        scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=req_tree.yview)
        req_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        req_tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Add requirements data
        for req in requirements:
            req_id, name, desc, req_for = req
            req_tree.insert("", tk.END, values=(
                req_id, name, desc or "", req_for
            ))
    
    def configure_check_requirements_tab(self, tab_frame):
        """Configure the Check Student Requirements tab"""
        # Search area
        search_frame = tk.Frame(tab_frame, bg="#ecf0f1")
        search_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(search_frame, text="Search Student:", bg="#ecf0f1").pack(side=tk.LEFT, padx=(0, 5))
        
        search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        search_entry.pack(side=tk.LEFT)
        
        search_button = tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 10),
            bg="#3498db",
            fg="white",
            command=lambda: self.search_students_for_requirements(search_entry.get(), students_tree)
        )
        search_button.pack(side=tk.LEFT, padx=10)
        
        # Students table
        table_frame = tk.Frame(tab_frame, bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create treeview
        columns = ("ID", "Name", "Student Type", "Status", "Requirements Complete")
        students_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Set column headings
        for col in columns:
            students_tree.heading(col, text=col)
            # Set column width
            students_tree.column(col, width=100 if col != "Name" else 150)
        
        # Add vertical scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=students_tree.yview)
        students_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        students_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load student data (only pending and confirmed students)
        enrollees = self.db.get_all_enrollees()
        for enrollee in enrollees:
            if enrollee[6] in ["Pending", "Confirmed"]:  # status
                (id, user_id, student_type, lrn, strand_id, section_id, status, 
                 requirements_complete, name, username, strand_code, section_name) = enrollee
                
                students_tree.insert("", tk.END, values=(
                    id, name, student_type, status, 
                    "Complete" if requirements_complete else "Incomplete"
                ))
        
        # Bind double-click to check requirements
        students_tree.bind("<Double-1>", lambda event: self.check_student_requirements(students_tree))
    
    def search_students_for_requirements(self, search_term, tree_view):
        """Search for students to check requirements"""
        if not search_term:
            # Reset to show all students
            for i in tree_view.get_children():
                tree_view.delete(i)
                
            enrollees = self.db.get_all_enrollees()
            for enrollee in enrollees:
                if enrollee[6] in ["Pending", "Confirmed"]:  # status
                    (id, user_id, student_type, lrn, strand_id, section_id, status, 
                     requirements_complete, name, username, strand_code, section_name) = enrollee
                    
                    tree_view.insert("", tk.END, values=(
                        id, name, student_type, status, 
                        "Complete" if requirements_complete else "Incomplete"
                    ))
            return
        
        # Clear existing data
        for i in tree_view.get_children():
            tree_view.delete(i)
        
        # Get all enrollees
        enrollees = self.db.get_all_enrollees()
        
        # Filter by search term and status
        for enrollee in enrollees:
            if enrollee[6] in ["Pending", "Confirmed"]:  # status
                (id, user_id, student_type, lrn, strand_id, section_id, status, 
                 requirements_complete, name, username, strand_code, section_name) = enrollee
                
                # Check if search term is in name
                if search_term.lower() in name.lower():
                    tree_view.insert("", tk.END, values=(
                        id, name, student_type, status, 
                        "Complete" if requirements_complete else "Incomplete"
                    ))
    
    def check_student_requirements(self, tree_view):
        """Check and update requirements for a selected student"""
        # Get selected item
        selection = tree_view.selection()
        if not selection:
            return
        
        # Get student ID
        student_id = tree_view.item(selection[0], "values")[0]
        
        # Find student
        student = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(student_id):
                student = e
                break
        
        if not student:
            messagebox.showerror("Error", "Student not found.")
            return
        
        # Unpack student details
        (id, user_id, student_type, lrn, strand_id, section_id, status, 
         requirements_complete, name, username, strand_code, section_name) = student
        
        # Create requirements window
        req_window = tk.Toplevel(self.root)
        req_window.title(f"Check Requirements - {name}")
        req_window.geometry("600x500")
        req_window.minsize(600, 500)
        
        # Center window
        screen_width = req_window.winfo_screenwidth()
        screen_height = req_window.winfo_screenheight()
        x = (screen_width - 600) // 2
        y = (screen_height - 500) // 2
        req_window.geometry(f"600x500+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(req_window, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_label = tk.Label(
            main_frame,
            text=f"Requirements for {name}",
            font=("Arial", 14, "bold"),
            bg="white"
        )
        header_label.pack(pady=10)
        
        # Status info
        status_frame = tk.Frame(main_frame, bg="white")
        status_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(status_frame, text=f"Student Type: {student_type}", font=("Arial", 11), bg="white").pack(side=tk.LEFT)
        tk.Label(
            status_frame, 
            text=f"Status: {requirements_complete}",
            font=("Arial", 11),
            bg="white",
            fg="#2ecc71" if requirements_complete else "#e74c3c"
        ).pack(side=tk.RIGHT)
        
        # Requirements list
        req_frame = tk.Frame(main_frame, bg="white", bd=1, relief=tk.GROOVE)
        req_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Canvas and scrollbar for requirements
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
        
        # Get requirements
        requirements = self.db.get_student_requirements(id)
        
        # Requirements header
        header_frame = tk.Frame(scrollable_frame, bg="white")
        header_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(header_frame, text="Requirement", font=("Arial", 11, "bold"), bg="white").grid(row=0, column=0, padx=10)
        tk.Label(header_frame, text="Status", font=("Arial", 11, "bold"), bg="white").grid(row=0, column=1, padx=10)
        tk.Label(header_frame, text="Date Submitted", font=("Arial", 11, "bold"), bg="white").grid(row=0, column=2, padx=10)
        tk.Label(header_frame, text="Action", font=("Arial", 11, "bold"), bg="white").grid(row=0, column=3, padx=10)
        
        # Add separator
        separator = ttk.Separator(scrollable_frame, orient="horizontal")
        separator.pack(fill=tk.X, pady=5)
        
        # Requirements rows
        for i, req in enumerate(requirements):
            req_id, name, desc, req_for, is_submitted, date_submitted = req
            
            row_frame = tk.Frame(scrollable_frame, bg="white")
            row_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(row_frame, text=name, font=("Arial", 11), bg="white", width=20, anchor="w").grid(row=0, column=0, padx=10, sticky="w")
            
            status_text = "Submitted" if is_submitted else "Not Submitted"
            status_color = "#2ecc71" if is_submitted else "#e74c3c"
            tk.Label(row_frame, text=status_text, font=("Arial", 11), bg="white", fg=status_color).grid(row=0, column=1, padx=10)
            
            date_text = date_submitted or "N/A"
            tk.Label(row_frame, text=date_text, font=("Arial", 11), bg="white").grid(row=0, column=2, padx=10)
            
            # Action button
            if is_submitted:
                mark_button = tk.Button(
                    row_frame,
                    text="Mark as Not Submitted",
                    font=("Arial", 9),
                    bg="#e74c3c",
                    fg="white",
                    command=lambda r_id=req_id: self.toggle_requirement_status(r_id, id, False, req_window, tree_view)
                )
            else:
                mark_button = tk.Button(
                    row_frame,
                    text="Mark as Submitted",
                    font=("Arial", 9),
                    bg="#2ecc71",
                    fg="white",
                    command=lambda r_id=req_id: self.toggle_requirement_status(r_id, id, True, req_window, tree_view)
                )
            
            mark_button.grid(row=0, column=3, padx=10)
        
        # Buttons at bottom
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        
        close_button = tk.Button(
            button_frame,
            text="Close",
            font=("Arial", 11),
            bg="#7f8c8d",
            fg="white",
            command=req_window.destroy
        )
        close_button.pack(side=tk.RIGHT)
    
    def toggle_requirement_status(self, requirement_id, student_id, is_submitted, window, tree_view):
        """Toggle a requirement's submission status"""
        # Update requirement in database
        success = self.db.update_student_requirement(student_id, requirement_id, is_submitted)
        
        if success:
            # Close the current window
            window.destroy()
            
            # Get the selected item in the tree view
            selection = tree_view.selection()
            if selection:
                # Update the tree view item
                student = None
                for e in self.db.get_all_enrollees():
                    if str(e[0]) == str(student_id):
                        student = e
                        break
                
                if student:
                    requirements_complete = student[7]  # Update from database
                    tree_view.item(selection[0], values=(
                        student_id, student[8], student[2], student[6],
                        "Complete" if requirements_complete else "Incomplete"
                    ))
            
            # Reopen the requirements check window
            self.check_student_requirements(tree_view)
        else:
            messagebox.showerror("Error", "Failed to update requirement status.")
    
    def export_report_to_pdf(self, report_type):
        """Export the selected report to PDF file"""
        # Ask for save location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title=f"Save {report_type} Report"
        )
        
        if not file_path:
            return  # User cancelled
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
            
            # Container for the 'Flowable' objects
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#34495e'),
                spaceAfter=12,
                fontName='Helvetica-Bold'
            )
            
            normal_style = styles['Normal']
            
            # Add title
            title = Paragraph(f"<b>{report_type}</b>", title_style)
            elements.append(title)
            
            # Add generation date
            date_text = f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            date_para = Paragraph(date_text, normal_style)
            elements.append(date_para)
            elements.append(Spacer(1, 20))
            
            # Add school header
            school_header = Paragraph(
                "<b>SHS Enrollment System</b><br/>Employee Report",
                ParagraphStyle('Center', parent=normal_style, alignment=TA_CENTER, fontSize=10)
            )
            elements.append(school_header)
            elements.append(Spacer(1, 30))
            
            if report_type == "Enrollment Statistics":
                # Get statistics
                stats = self.db.get_enrollment_stats()
                
                # Summary section
                elements.append(Paragraph("Enrollment Summary", heading_style))
                elements.append(Spacer(1, 12))
                
                summary_data = [
                    ['Metric', 'Count'],
                    ['Total Enrollees', str(stats.get("total_enrollees", 0))],
                    ['Pending Enrollees', str(stats.get("by_status", {}).get("Pending", 0))],
                    ['Confirmed Enrollees', str(stats.get("by_status", {}).get("Confirmed", 0))],
                    ['Rejected Enrollees', str(stats.get("by_status", {}).get("Rejected", 0))],
                    ['New Students', str(stats.get("by_type", {}).get("New", 0))],
                    ['Old Students', str(stats.get("by_type", {}).get("Old", 0))]
                ]
                
                summary_table = Table(summary_data, colWidths=[4*inch, 2*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(summary_table)
                elements.append(Spacer(1, 30))
                
                # By Status section
                elements.append(Paragraph("Enrollees by Status", heading_style))
                elements.append(Spacer(1, 12))
                
                status_data = [['Status', 'Count']]
                for status, count in stats.get("by_status", {}).items():
                    status_data.append([status, str(count)])
                
                status_table = Table(status_data, colWidths=[3*inch, 3*inch])
                status_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(status_table)
                elements.append(Spacer(1, 30))
                
                # By Strand section
                elements.append(Paragraph("Enrollees by Strand", heading_style))
                elements.append(Spacer(1, 12))
                
                strand_data = [['Strand', 'Count']]
                for strand, count in stats.get("by_strand", {}).items():
                    strand_data.append([strand, str(count)])
                
                strand_table = Table(strand_data, colWidths=[3*inch, 3*inch])
                strand_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(strand_table)
                
            elif report_type == "Enrollees by Strand":
                # Get statistics
                stats = self.db.get_enrollment_stats()
                strand_data = stats.get("by_strand", {})
                
                # Calculate total for percentage
                total = stats.get("total_enrollees", 0)
                if total == 0:
                    total = 1  # Avoid division by zero
                
                elements.append(Paragraph("Strand Distribution", heading_style))
                elements.append(Spacer(1, 12))
                
                table_data = [['Strand', 'Number of Enrollees', 'Percentage']]
                for strand, count in strand_data.items():
                    percentage = (count / total) * 100
                    table_data.append([strand, str(count), f"{percentage:.1f}%"])
                
                table = Table(table_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(table)
                
            elif report_type == "Requirements Status":
                # Get all enrollees
                enrollees = self.db.get_all_enrollees()
                
                elements.append(Paragraph("Requirements Status Overview", heading_style))
                elements.append(Spacer(1, 12))
                
                table_data = [['Student', 'Student Type', 'Requirements Complete', 'Missing Requirements']]
                
                for enrollee in enrollees:
                    (id, user_id, student_type, lrn, strand_id, section_id, status, 
                    requirements_complete, name, username, strand_code, section_name) = enrollee
                    
                    # Get missing requirements
                    requirements = self.db.get_student_requirements(id)
                    missing = []
                    for req in requirements:
                        if not req[4]:  # is_submitted
                            missing.append(req[1])  # req name
                    
                    missing_text = ", ".join(missing) if missing else "None"
                    
                    # Wrap long missing requirements text
                    if len(missing_text) > 40:
                        missing_text = missing_text[:37] + "..."
                    
                    table_data.append([
                        name,
                        student_type,
                        "Yes" if requirements_complete else "No",
                        missing_text
                    ])
                
                table = Table(table_data, colWidths=[1.8*inch, 1.2*inch, 1.3*inch, 2.2*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP')
                ]))
                elements.append(table)
            
            # Add footer
            elements.append(Spacer(1, 30))
            footer_text = "This is a system-generated report from the SHS Enrollment System - Employee Module"
            footer = Paragraph(
                footer_text,
                ParagraphStyle('Footer', parent=normal_style, alignment=TA_CENTER, fontSize=8, textColor=colors.grey)
            )
            elements.append(footer)
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Export Successful", f"Report exported to {file_path}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def generate_report(self, report_type, report_frame):
        """Generate and display the selected report"""
        # Clear existing content
        for widget in report_frame.winfo_children():
            widget.destroy()
        
        # Header
        header_label = tk.Label(
            report_frame,
            text=report_type,
            font=("Arial", 14, "bold"),
            bg="white"
        )
        header_label.pack(pady=10)
        
        # Get current date
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        date_label = tk.Label(
            report_frame,
            text=f"Generated on: {current_date}",
            font=("Arial", 10),
            bg="white"
        )
        date_label.pack(pady=(0, 20))
        
        # Generate different reports based on selection
        if report_type == "Enrollment Statistics":
            self.generate_enrollment_stats_report(report_frame)
        elif report_type == "Enrollees by Strand":
            self.generate_enrollees_by_strand_report(report_frame)
        elif report_type == "Requirements Status":
            self.generate_requirements_status_report(report_frame)
    
    def generate_enrollment_stats_report(self, report_frame):
        """Generate enrollment statistics report"""
        # Get statistics from database
        stats = self.db.get_enrollment_stats()
        
        # Create frame for statistics
        stats_frame = tk.Frame(report_frame, bg="white")
        stats_frame.pack(fill=tk.X, pady=10)
        
        # Total enrollees
        tk.Label(stats_frame, text="Total Enrollees:", font=("Arial", 12, "bold"), bg="white").grid(row=0, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(stats.get("total_enrollees", 0)), font=("Arial", 12), bg="white").grid(row=0, column=1, sticky="w", padx=20, pady=5)
        
        # Enrollees by status
        pending = stats.get("by_status", {}).get("Pending", 0)
        confirmed = stats.get("by_status", {}).get("Confirmed", 0)
        rejected = stats.get("by_status", {}).get("Rejected", 0)
        
        tk.Label(stats_frame, text="Pending Enrollees:", font=("Arial", 12, "bold"), bg="white").grid(row=1, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(pending), font=("Arial", 12), bg="white").grid(row=1, column=1, sticky="w", padx=20, pady=5)
        
        tk.Label(stats_frame, text="Confirmed Enrollees:", font=("Arial", 12, "bold"), bg="white").grid(row=2, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(confirmed), font=("Arial", 12), bg="white").grid(row=2, column=1, sticky="w", padx=20, pady=5)
        
        tk.Label(stats_frame, text="Rejected Enrollees:", font=("Arial", 12, "bold"), bg="white").grid(row=3, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(rejected), font=("Arial", 12), bg="white").grid(row=3, column=1, sticky="w", padx=20, pady=5)
        
        # Enrollees by student type
        new_students = stats.get("by_type", {}).get("New", 0)
        old_students = stats.get("by_type", {}).get("Old", 0)
        
        tk.Label(stats_frame, text="New Students:", font=("Arial", 12, "bold"), bg="white").grid(row=4, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(new_students), font=("Arial", 12), bg="white").grid(row=4, column=1, sticky="w", padx=20, pady=5)
        
        tk.Label(stats_frame, text="Old Students:", font=("Arial", 12, "bold"), bg="white").grid(row=5, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(old_students), font=("Arial", 12), bg="white").grid(row=5, column=1, sticky="w", padx=20, pady=5)
    
    def generate_enrollees_by_strand_report(self, report_frame):
        """Generate enrollees by strand report"""
        # Get statistics from database
        stats = self.db.get_enrollment_stats()
        strand_data = stats.get("by_strand", {})
        
        # Create treeview for the report
        columns = ("Strand", "Number of Enrollees", "Percentage")
        tree = ttk.Treeview(report_frame, columns=columns, show="headings")
        
        # Set column headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add vertical scrollbar
        scrollbar = ttk.Scrollbar(report_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Calculate total for percentage
        total = stats.get("total_enrollees", 0)
        if total == 0:
            total = 1  # Avoid division by zero
        
        # Add data to treeview
        for strand, count in strand_data.items():
            percentage = (count / total) * 100
            tree.insert("", tk.END, values=(
                strand, count, f"{percentage:.1f}%"
            ))
    
    def generate_requirements_status_report(self, report_frame):
        """Generate requirements status report"""
        # Get all enrollees
        enrollees = self.db.get_all_enrollees()
        
        # Create treeview for the report
        columns = ("Student", "Student Type", "Requirements Complete", "Missing Requirements")
        tree = ttk.Treeview(report_frame, columns=columns, show="headings")
        
        # Set column headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add vertical scrollbar
        scrollbar = ttk.Scrollbar(report_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Add data to treeview
        for enrollee in enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, 
             requirements_complete, name, username, strand_code, section_name) = enrollee
            
            # Get missing requirements
            requirements = self.db.get_student_requirements(id)
            missing = []
            for req in requirements:
                if not req[4]:  # is_submitted
                    missing.append(req[1])  # req name
            
            missing_text = ", ".join(missing) if missing else "None"
            
            tree.insert("", tk.END, values=(
                name, student_type, 
                "Yes" if requirements_complete else "No",
                missing_text
            ))
    
    def export_report_to_pdf(self, report_type):
        """Export the selected report to PDF file"""
        # Ask for save location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title=f"Save {report_type} Report"
        )
        
        if not file_path:
            return  # User cancelled
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
            
            # Container for the 'Flowable' objects
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#34495e'),
                spaceAfter=12,
                fontName='Helvetica-Bold'
            )
            
            normal_style = styles['Normal']
            
            # Add title
            title = Paragraph(f"<b>{report_type}</b>", title_style)
            elements.append(title)
            
            # Add generation date
            date_text = f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            date_para = Paragraph(date_text, normal_style)
            elements.append(date_para)
            elements.append(Spacer(1, 20))
            
            # Add school header
            school_header = Paragraph(
                "<b>SHS Enrollment System</b><br/>Employee Report",
                ParagraphStyle('Center', parent=normal_style, alignment=TA_CENTER, fontSize=10)
            )
            elements.append(school_header)
            elements.append(Spacer(1, 30))
            
            if report_type == "Enrollment Statistics":
                # Get statistics
                stats = self.db.get_enrollment_stats()
                
                # Summary section
                elements.append(Paragraph("Enrollment Summary", heading_style))
                elements.append(Spacer(1, 12))
                
                summary_data = [
                    ['Metric', 'Count'],
                    ['Total Enrollees', str(stats.get("total_enrollees", 0))],
                    ['Pending Enrollees', str(stats.get("by_status", {}).get("Pending", 0))],
                    ['Confirmed Enrollees', str(stats.get("by_status", {}).get("Confirmed", 0))],
                    ['Rejected Enrollees', str(stats.get("by_status", {}).get("Rejected", 0))],
                    ['New Students', str(stats.get("by_type", {}).get("New", 0))],
                    ['Old Students', str(stats.get("by_type", {}).get("Old", 0))]
                ]
                
                summary_table = Table(summary_data, colWidths=[4*inch, 2*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(summary_table)
                elements.append(Spacer(1, 30))
                
                # By Status section
                elements.append(Paragraph("Enrollees by Status", heading_style))
                elements.append(Spacer(1, 12))
                
                status_data = [['Status', 'Count']]
                for status, count in stats.get("by_status", {}).items():
                    status_data.append([status, str(count)])
                
                status_table = Table(status_data, colWidths=[3*inch, 3*inch])
                status_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(status_table)
                elements.append(Spacer(1, 30))
                
                # By Strand section
                elements.append(Paragraph("Enrollees by Strand", heading_style))
                elements.append(Spacer(1, 12))
                
                strand_data = [['Strand', 'Count']]
                for strand, count in stats.get("by_strand", {}).items():
                    strand_data.append([strand, str(count)])
                
                strand_table = Table(strand_data, colWidths=[3*inch, 3*inch])
                strand_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(strand_table)
                
            elif report_type == "Enrollees by Strand":
                # Get statistics
                stats = self.db.get_enrollment_stats()
                strand_data = stats.get("by_strand", {})
                
                # Calculate total for percentage
                total = stats.get("total_enrollees", 0)
                if total == 0:
                    total = 1  # Avoid division by zero
                
                elements.append(Paragraph("Strand Distribution", heading_style))
                elements.append(Spacer(1, 12))
                
                table_data = [['Strand', 'Number of Enrollees', 'Percentage']]
                for strand, count in strand_data.items():
                    percentage = (count / total) * 100
                    table_data.append([strand, str(count), f"{percentage:.1f}%"])
                
                table = Table(table_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(table)
                
            elif report_type == "Requirements Status":
                # Get all enrollees
                enrollees = self.db.get_all_enrollees()
                
                elements.append(Paragraph("Requirements Status Overview", heading_style))
                elements.append(Spacer(1, 12))
                
                table_data = [['Student', 'Student Type', 'Requirements Complete', 'Missing Requirements']]
                
                for enrollee in enrollees:
                    (id, user_id, student_type, lrn, strand_id, section_id, status, 
                    requirements_complete, name, username, strand_code, section_name) = enrollee
                    
                    # Get missing requirements
                    requirements = self.db.get_student_requirements(id)
                    missing = []
                    for req in requirements:
                        if not req[4]:  # is_submitted
                            missing.append(req[1])  # req name
                    
                    missing_text = ", ".join(missing) if missing else "None"
                    
                    # Wrap long missing requirements text
                    if len(missing_text) > 40:
                        missing_text = missing_text[:37] + "..."
                    
                    table_data.append([
                        name,
                        student_type,
                        "Yes" if requirements_complete else "No",
                        missing_text
                    ])
                
                table = Table(table_data, colWidths=[1.8*inch, 1.2*inch, 1.3*inch, 2.2*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP')
                ]))
                elements.append(table)
            
            # Add footer
            elements.append(Spacer(1, 30))
            footer_text = "This is a system-generated report from the SHS Enrollment System - Employee Module"
            footer = Paragraph(
                footer_text,
                ParagraphStyle('Footer', parent=normal_style, alignment=TA_CENTER, fontSize=8, textColor=colors.grey)
            )
            elements.append(footer)
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Export Successful", f"Report exported to {file_path}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
    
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