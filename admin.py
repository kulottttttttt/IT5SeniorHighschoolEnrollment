import tkinter as tk
from tkinter import ttk, messagebox, font
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import Database
import datetime
from tkinter import simpledialog, filedialog
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io

class AdminDashboard:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.db = Database()
        self.user_id, self.username, _, self.role, self.name, self.email, _ = user
        self.root.title(f"SHS Enrollment System - Admin: {self.name}")
        self.root.geometry("1200x700")
        self.root.minsize(900, 600)
        self.center_window()
        self.create_layout()
        self.show_dashboard_page()

    def center_window(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = 1200
        height = 700
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_layout(self):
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
        header_frame = tk.Frame(self.sidebar, bg="#1a2733", height=100)
        header_frame.pack(fill=tk.X)
        app_label = tk.Label(header_frame, text="SHS Enrollment\nSystem", font=("Segoe UI", 14, "bold"), bg="#1a2733", fg="white")
        app_label.pack(pady=20)
        user_frame = tk.Frame(self.sidebar, bg="#1a2733", height=80)
        user_frame.pack(fill=tk.X)
        user_label = tk.Label(user_frame, text=f"Welcome,\n{self.name}", font=("Segoe UI", 10), bg="#1a2733", fg="white")
        user_label.pack(pady=10)
        menu_frame = tk.Frame(self.sidebar, bg="#1a2733")
        menu_frame.pack(fill=tk.BOTH, expand=True)
        menu_items = [
            ("Dashboard", self.show_dashboard_page),
            ("View Enrollees", self.show_enrollees_page),
            ("Manage Enrollees", self.show_manage_enrollees_page),
            ("Confirm Enrollees", self.show_confirm_enrollees_page),
            ("Subjects & Sections", self.show_subjects_page),
            ("Reports", self.show_reports_page)
        ]
        self.menu_buttons = []
        for text, command in menu_items:
            button = tk.Button(menu_frame, text=text, font=("Segoe UI", 11), bg="#1a2733", fg="white", bd=0, activebackground="#34495e", activeforeground="white", anchor="w", padx=20, pady=10, command=command)
            button.pack(fill=tk.X)
            self.menu_buttons.append(button)
        logout_frame = tk.Frame(self.sidebar, bg="#1a2733", height=50)
        logout_frame.pack(fill=tk.X, side=tk.BOTTOM)
        logout_button = tk.Button(logout_frame, text="Logout", font=("Segoe UI", 11), bg="#e74c3c", fg="white", bd=0, padx=20, pady=5, command=self.logout)
        logout_button.pack(pady=10)

    def create_content_frames(self):
        self.frames = {}
        self.frames["dashboard"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["enrollees"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["manage_enrollees"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["confirm_enrollees"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["subjects"] = tk.Frame(self.content_area, bg="#f5f7fa")
        self.frames["reports"] = tk.Frame(self.content_area, bg="#f5f7fa")

    def show_frame(self, frame_name):
        for frame in self.frames.values():
            frame.pack_forget()
        for button in self.menu_buttons:
            button.configure(bg="#1a2733")
        index = list(self.frames.keys()).index(frame_name)
        if index < len(self.menu_buttons):
            self.menu_buttons[index].configure(bg="#34495e")
        self.frames[frame_name].pack(fill=tk.BOTH, expand=True)

    def show_dashboard_page(self):
        self.show_frame("dashboard")
        for widget in self.frames["dashboard"].winfo_children():
            widget.destroy()
        
        # Create canvas and scrollbar for scrolling
        canvas = tk.Canvas(self.frames["dashboard"], bg="#f5f7fa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.frames["dashboard"], orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#f5f7fa")
        
        # Configure scrolling - UPDATED
        def on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Set canvas width to match scrollable_frame width
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas resize to update window width
        canvas.bind("<Configure>", on_frame_configure)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # NOW ALL CONTENT GOES INTO scrollable_frame
        header_frame = tk.Frame(scrollable_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        header_label = tk.Label(header_frame, text="Admin Dashboard", font=("Segoe UI", 18, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        current_time = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
        time_label = tk.Label(header_frame, text=current_time, font=("Segoe UI", 10), bg="#f5f7fa")
        time_label.pack(side=tk.RIGHT)
        
        stats = self.db.get_enrollment_stats()
        
        content_frame = tk.Frame(scrollable_frame, bg="#f5f7fa")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        content_frame.columnconfigure(2, weight=1)
        
        self.create_stat_card(content_frame, 0, 0, "Total Enrollees", stats.get("total_enrollees", 0), "#3498db")
        pending = stats.get("by_status", {}).get("Pending", 0)
        confirmed = stats.get("by_status", {}).get("Confirmed", 0)
        rejected = stats.get("by_status", {}).get("Rejected", 0)
        self.create_stat_card(content_frame, 0, 1, "Pending Enrollees", pending, "#f39c12")
        self.create_stat_card(content_frame, 1, 0, "Confirmed Enrollees", confirmed, "#2ecc71")
        self.create_stat_card(content_frame, 1, 1, "Rejected Enrollees", rejected, "#e74c3c")
        new_students = stats.get("by_type", {}).get("New", 0)
        old_students = stats.get("by_type", {}).get("Old", 0)
        self.create_stat_card(content_frame, 2, 0, "New Students", new_students, "#9b59b6")
        self.create_stat_card(content_frame, 2, 1, "Old Students", old_students, "#1abc9c")
        
        charts_frame = tk.Frame(scrollable_frame, bg="#f5f7fa", height=300)
        charts_frame.pack(fill=tk.X, padx=20, pady=10)
        self.create_enrollment_charts(charts_frame, stats)

    def create_stat_card(self, parent, row, col, title, value, color):
        card = tk.Frame(parent, bg="white", bd=0, relief=tk.RIDGE, highlightbackground="#e0e0e0", highlightthickness=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        header = tk.Frame(card, bg=color, height=5)
        header.pack(fill=tk.X)
        title_label = tk.Label(card, text=title, font=("Segoe UI", 13), bg="white")
        title_label.pack(pady=(15, 5))
        value_label = tk.Label(card, text=str(value), font=("Segoe UI", 22, "bold"), bg="white")
        value_label.pack(pady=(5, 15))

    def create_enrollment_charts(self, parent, stats):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        chart1_frame = tk.Frame(parent, bg="white", bd=1, relief=tk.GROOVE)
        chart1_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        fig1 = plt.Figure(figsize=(5, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        strand_data = stats.get("by_strand", {})
        labels = list(strand_data.keys())
        sizes = list(strand_data.values())
        if not sizes:
            labels = ['No Data']
            sizes = [1]
        ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax1.set_title('Enrollees by Strand')
        ax1.axis('equal')
        chart1_label = tk.Label(chart1_frame, text="Enrollees by Strand", font=("Arial", 12, "bold"), bg="white")
        chart1_label.pack(pady=5)
        canvas1 = FigureCanvasTkAgg(fig1, chart1_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        chart2_frame = tk.Frame(parent, bg="white", bd=1, relief=tk.GROOVE)
        chart2_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        fig2 = plt.Figure(figsize=(5, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        status_data = stats.get("by_status", {})
        labels = list(status_data.keys())
        values = list(status_data.values())
        if not values:
            labels = ['No Data']
            values = [0]
        bars = ax2.bar(labels, values, color=['#f39c12', '#2ecc71', '#e74c3c'])
        ax2.set_title('Enrollees by Status')
        ax2.set_ylabel('Number of Enrollees')
        for bar in bars:
            height = bar.get_height()
            ax2.annotate(f'{height}', xy=(bar.get_x() + bar.get_width() / 2, height), xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')
        chart2_label = tk.Label(chart2_frame, text="Enrollees by Status", font=("Arial", 12, "bold"), bg="white")
        chart2_label.pack(pady=5)
        canvas2 = FigureCanvasTkAgg(fig2, chart2_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def show_enrollees_page(self):
        self.show_frame("enrollees")
        for widget in self.frames["enrollees"].winfo_children():
            widget.destroy()
        header_frame = tk.Frame(self.frames["enrollees"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        header_label = tk.Label(header_frame, text="View All Enrollees", font=("Segoe UI", 18, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        refresh_button = tk.Button(header_frame, text="Refresh", font=("Segoe UI", 11), bg="#3498db", fg="white", command=self.show_enrollees_page)
        refresh_button.pack(side=tk.RIGHT)
        export_button = tk.Button(header_frame, text="Export to CSV", font=("Segoe UI", 11), bg="#27ae60", fg="white", command=lambda: self.export_enrollees_to_csv())
        export_button.pack(side=tk.RIGHT, padx=10)
        filter_frame = tk.Frame(self.frames["enrollees"], bg="#f5f7fa")
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        tk.Label(filter_frame, text="Status:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        status_var = tk.StringVar(value="All")
        status_options = ["All", "Pending", "Confirmed", "Rejected"]
        status_menu = ttk.Combobox(filter_frame, textvariable=status_var, values=status_options, width=10)
        status_menu.pack(side=tk.LEFT, padx=(0, 20))
        tk.Label(filter_frame, text="Strand:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        strands = self.db.get_all_strands()
        strand_options = ["All"] + [strand[1] for strand in strands]
        strand_var = tk.StringVar(value="All")
        strand_menu = ttk.Combobox(filter_frame, textvariable=strand_var, values=strand_options, width=20)
        strand_menu.pack(side=tk.LEFT, padx=(0, 20))
        tk.Label(filter_frame, text="Student Type:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        type_var = tk.StringVar(value="All")
        type_options = ["All", "New", "Old"]
        type_menu = ttk.Combobox(filter_frame, textvariable=type_var, values=type_options, width=10)
        type_menu.pack(side=tk.LEFT)
        apply_button = tk.Button(filter_frame, text="Apply Filter", font=("Segoe UI", 11), bg="#3498db", fg="white", command=lambda: self.filter_enrollees(status_var.get(), strand_var.get(), type_var.get(), enrollees_tree))
        apply_button.pack(side=tk.RIGHT)
        table_frame = tk.Frame(self.frames["enrollees"], bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        columns = ("ID", "Name", "Username", "Student Type", "LRN", "Strand", "Section", "Status")
        enrollees_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            enrollees_tree.heading(col, text=col)
            enrollees_tree.column(col, width=100 if col != "Name" else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=enrollees_tree.yview)
        enrollees_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        enrollees_tree.pack(fill=tk.BOTH, expand=True)
        enrollees_tree.bind("<Double-1>", lambda event: self.view_enrollee_details_from_tree(enrollees_tree))
        self.load_enrollees_data(enrollees_tree)

    def load_enrollees_data(self, tree_view, status=None, strand=None, student_type=None):
        for i in tree_view.get_children():
            tree_view.delete(i)
        enrollees = self.db.get_all_enrollees(status)
        filtered_enrollees = []
        for enrollee in enrollees:
            if strand and strand != "All":
                strand_id = enrollee[7]
                if strand_id:
                    strand_record = self.db.get_strand_by_id(strand_id)
                    if strand_record and strand_record[2] != strand:
                        continue
                else:
                    continue
            if student_type and student_type != "All" and enrollee[2] != student_type:
                continue
            filtered_enrollees.append(enrollee)
        for enrollee in filtered_enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
            tree_view.insert("", tk.END, values=(id, name, username, student_type, lrn, strand_code or "Not Assigned", section_name or "Not Assigned", status))

    def filter_enrollees(self, status, strand, student_type, tree_view):
        status_filter = None if status == "All" else status
        self.load_enrollees_data(tree_view, status_filter, strand, student_type)

    def export_enrollees_to_csv(self):
        enrollees = self.db.get_all_enrollees()
        if not enrollees:
            messagebox.showinfo("Export", "No data to export.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")], title="Save Enrollees List")
        if not file_path:
            return
        try:
            with open(file_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["ID", "Name", "Username", "Student Type", "LRN", "Strand", "Section", "Status", "Requirements Complete"])
                for enrollee in enrollees:
                    (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
                    writer.writerow([id, name, username, student_type, lrn, strand_code or "Not Assigned", section_name or "Not Assigned", status, "Yes" if requirements_complete else "No"])
            messagebox.showinfo("Export Successful", f"Enrollees list exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {str(e)}")

    def view_enrollee_details_from_tree(self, tree_view):
        selection = tree_view.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an enrollee to view.")
            return
        enrollee_id = tree_view.item(selection[0], "values")[0]
        enrollee = None
        enrollees = self.db.get_all_enrollees()
        for e in enrollees:
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        if enrollee:
            self.view_enrollee_details(enrollee)
        else:
            messagebox.showerror("Error", "Enrollee details not found.")

    def view_enrollee_details(self, enrollee):
        detail_window = tk.Toplevel(self.root)
        detail_window.title("Enrollee Details")
        detail_window.geometry("800x600")
        detail_window.minsize(800, 600)
        screen_width = detail_window.winfo_screenwidth()
        screen_height = detail_window.winfo_screenheight()
        x = (screen_width - 800) // 2
        y = (screen_height - 600) // 2
        detail_window.geometry(f"800x600+{x}+{y}")
        if not enrollee:
            messagebox.showerror("Error", "Enrollee details not found.")
            detail_window.destroy()
            return
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
        notebook = ttk.Notebook(detail_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        basic_tab = tk.Frame(notebook, bg="white")
        notebook.add(basic_tab, text="Basic Information")
        basic_frame = tk.Frame(basic_tab, bg="white")
        basic_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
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
            tk.Label(basic_frame, text=field, font=field_font, bg="white", anchor="e").grid(row=i, column=0, padx=(0, 10), pady=5, sticky="e")
            tk.Label(basic_frame, text=value, font=value_font, bg="white", anchor="w").grid(row=i, column=1, padx=0, pady=5, sticky="w")
        req_tab = tk.Frame(notebook, bg="white")
        notebook.add(req_tab, text="Requirements")
        req_frame = tk.Frame(req_tab, bg="white")
        req_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        requirements = self.db.get_student_requirements(id)
        req_columns = ("Requirement", "Description", "Submitted", "Date Submitted")
        req_tree = ttk.Treeview(req_frame, columns=req_columns, show="headings")
        for col in req_columns:
            req_tree.heading(col, text=col)
            req_tree.column(col, width=150)
        req_tree.pack(fill=tk.BOTH, expand=True)
        for req in requirements:
            req_id, name, desc, req_for, is_submitted, date_submitted = req
            req_tree.insert("", tk.END, values=(name, desc, "Yes" if is_submitted else "No", date_submitted or "N/A"))
        subjects_tab = tk.Frame(notebook, bg="white")
        notebook.add(subjects_tab, text="Subjects & Schedule")
        subjects_frame = tk.Frame(subjects_tab, bg="white")
        subjects_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        enrollment = self.db.get_student_enrollment(id)
        if enrollment:
            enrollment_id = enrollment[0]
            subjects = self.db.get_enrollment_subjects(enrollment_id)
            sub_columns = ("Subject Code", "Subject Name", "Day", "Start Time", "End Time", "Section")
            sub_tree = ttk.Treeview(subjects_frame, columns=sub_columns, show="headings")
            for col in sub_columns:
                sub_tree.heading(col, text=col)
                sub_tree.column(col, width=100)
            sub_tree.pack(fill=tk.BOTH, expand=True)
            for sub in subjects:
                sub_tree.insert("", tk.END, values=(sub[4], sub[5], sub[8], sub[9], sub[10], sub[11]))
        else:
            no_data_label = tk.Label(subjects_frame, text="No enrollment or subjects data available.", font=("Arial", 12), bg="white")
            no_data_label.pack(pady=50)
        button_frame = tk.Frame(detail_window, bg="#ecf0f1", height=50)
        button_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=20)
        edit_button = tk.Button(button_frame, text="Edit Information", font=("Arial", 10), bg="#3498db", fg="white", command=lambda: self.edit_enrollee(enrollee, detail_window))
        edit_button.pack(side=tk.LEFT, padx=(0, 10))
        close_button = tk.Button(button_frame, text="Close", font=("Arial", 10), bg="#7f8c8d", fg="white", command=detail_window.destroy)
        close_button.pack(side=tk.RIGHT)

    def show_manage_enrollees_page(self):
        self.show_frame("manage_enrollees")
        for widget in self.frames["manage_enrollees"].winfo_children():
            widget.destroy()
        header_frame = tk.Frame(self.frames["manage_enrollees"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        header_label = tk.Label(header_frame, text="Manage Enrollees", font=("Segoe UI", 16, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        add_button = tk.Button(header_frame, text="Add New Student", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=self.add_new_student)
        add_button.pack(side=tk.RIGHT)
        table_frame = tk.Frame(self.frames["manage_enrollees"], bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        columns = ("ID", "Name", "Username", "Student Type", "Strand", "Status", "Actions")
        enrollees_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            enrollees_tree.heading(col, text=col)
            enrollees_tree.column(col, width=100 if col not in ["Name", "Actions"] else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=enrollees_tree.yview)
        enrollees_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        enrollees_tree.pack(fill=tk.BOTH, expand=True)
        self.load_enrollees_for_management(enrollees_tree)

    def load_enrollees_for_management(self, tree_view):
        for i in tree_view.get_children():
            tree_view.delete(i)
        enrollees = self.db.get_all_enrollees()
        
        # Remove the old bind first
        tree_view.unbind("<ButtonRelease-1>")
        
        for enrollee in enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
            tree_view.insert("", tk.END, values=(id, name, username, student_type, strand_code or "Not Assigned", status, "Edit | Delete"))
        
        # Use double-click for edit instead
        tree_view.bind("<Double-1>", lambda event: self.on_tree_double_click(event, tree_view))
        tree_view.bind("<Button-3>", lambda event: self.on_tree_right_click(event, tree_view))  # Right-click for delete

    # Add these new methods:
    def on_tree_double_click(self, event, tree_view):
        item = tree_view.identify_row(event.y)
        if item:
            enrollee_id = tree_view.item(item, "values")[0]
            self.edit_enrollee_from_list(enrollee_id, tree_view)

    def on_tree_right_click(self, event, tree_view):
        item = tree_view.identify_row(event.y)
        if item:
            enrollee_id = tree_view.item(item, "values")[0]
            # Show context menu
            menu = tk.Menu(tree_view, tearoff=0)
            menu.add_command(label="Edit", command=lambda: self.edit_enrollee_from_list(enrollee_id, tree_view))
            menu.add_command(label="Delete", command=lambda: self.delete_enrollee(enrollee_id, tree_view))
            menu.post(event.x_root, event.y_root)

    def handle_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#7":  # Actions column
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        enrollee_id = tree_view.item(item, "values")[0]
        
        # Get the cell bounding box
        cell_box = tree_view.bbox(item, column)
        if not cell_box:
            return
        
        # Calculate relative position within the cell
        cell_x, cell_y, cell_width, cell_height = cell_box
        relative_x = event.x - cell_x
        
        # Divide cell into two zones: 0-60% = Edit, 60%-100% = Delete
        if relative_x < (cell_width * 0.6):
            self.edit_enrollee_from_list(enrollee_id, tree_view)
        else:
            self.delete_enrollee(enrollee_id, tree_view)

    def edit_enrollee_from_list(self, enrollee_id, tree_view):
        enrollee = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        if not enrollee:
            messagebox.showerror("Error", "Enrollee not found.")
            return
        self.edit_enrollee(enrollee)
        self.root.after(1000, lambda: self.load_enrollees_for_management(tree_view))

    def delete_enrollee(self, enrollee_id, tree_view):
        if not messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this enrollee? This action cannot be undone."):
            return
        messagebox.showinfo("Delete Enrollee", f"Enrollee ID {enrollee_id} would be deleted. (This is just a placeholder - implement actual deletion in database.py)")
        self.load_enrollees_for_management(tree_view)

    def add_new_student(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add New Student")
        add_window.geometry("500x600")
        add_window.minsize(500, 600)
        screen_width = add_window.winfo_screenwidth()
        screen_height = add_window.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 600) // 2
        add_window.geometry(f"500x600+{x}+{y}")
        form_frame = tk.Frame(add_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Add New Student", font=("Arial", 16, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Username:", bg="white", anchor="w").pack(fill=tk.X)
        username_entry = tk.Entry(fields_frame, font=("Arial", 11))
        username_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Password:", bg="white", anchor="w").pack(fill=tk.X)
        password_entry = tk.Entry(fields_frame, font=("Arial", 11), show="*")
        password_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Full Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Email:", bg="white", anchor="w").pack(fill=tk.X)
        email_entry = tk.Entry(fields_frame, font=("Arial", 11))
        email_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Student Type:", bg="white", anchor="w").pack(fill=tk.X)
        type_var = tk.StringVar(value="New")
        type_frame = tk.Frame(fields_frame, bg="white")
        type_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Radiobutton(type_frame, text="New Student", variable=type_var, value="New", bg="white").pack(side=tk.LEFT, padx=(0, 20))
        tk.Radiobutton(type_frame, text="Old Student", variable=type_var, value="Old", bg="white").pack(side=tk.LEFT)
        tk.Label(fields_frame, text="LRN (optional):", bg="white", anchor="w").pack(fill=tk.X)
        lrn_entry = tk.Entry(fields_frame, font=("Arial", 11))
        lrn_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_var = tk.StringVar()
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var)
        strand_dropdown['values'] = [strand[1] for strand in strands]
        if strands:
            strand_dropdown.current(0)
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Section (can be assigned later):", bg="white", anchor="w").pack(fill=tk.X)
        section_var = tk.StringVar(value="")
        section_dropdown = ttk.Combobox(fields_frame, textvariable=section_var)
        section_dropdown.pack(fill=tk.X, pady=(0, 10))
        def update_sections(*args):
            strand_id = None
            for strand in strands:
                if strand[1] == strand_var.get():
                    strand_id = strand[0]
                    break
            if strand_id:
                sections = self.db.get_sections_by_strand(strand_id)
                section_dropdown['values'] = [""] + [sec[1] for sec in sections]
            else:
                section_dropdown['values'] = [""]
        strand_var.trace("w", update_sections)
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=20)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 11), bg="#e74c3c", fg="white", command=add_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save", font=("Arial", 11), bg="#27ae60", fg="white", command=lambda: self.save_new_student(username_entry.get(), password_entry.get(), name_entry.get(), email_entry.get(), type_var.get(), lrn_entry.get(), strand_var.get(), section_var.get(), add_window))
        save_button.pack(side=tk.RIGHT)

    def save_new_student(self, username, password, name, email, student_type, lrn, strand_name, section_name, window):
        if not username or not password or not name:
            messagebox.showerror("Error", "Username, password and name are required.")
            return
        strand_id = None
        strands = self.db.get_all_strands()
        for strand in strands:
            if strand[1] == strand_name:
                strand_id = strand[0]
                break
        section_id = None
        if section_name and strand_id:
            sections = self.db.get_sections_by_strand(strand_id)
            for section in sections:
                if section[1] == section_name:
                    section_id = section[0]
                    break
        if not self.db.add_user(username, password, "student", name, email):
            messagebox.showerror("Error", f"Username '{username}' already exists.")
            return
        user = self.db.get_user(username, password)
        if not user:
            messagebox.showerror("Error", "Failed to retrieve user information.")
            return
        user_id = user[0]
        if not self.db.add_student_details(user_id, student_type, lrn, strand_id, section_id):
            messagebox.showerror("Error", "Failed to add student details.")
            return
        messagebox.showinfo("Success", f"Student {name} added successfully.")
        window.destroy()
        if self.frames.get("manage_enrollees").winfo_viewable():
            self.show_manage_enrollees_page()

    def edit_enrollee(self, enrollee, detail_window=None):
        (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Enrollee Information")
        edit_window.geometry("500x600")
        edit_window.minsize(500, 600)
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 600) // 2
        edit_window.geometry(f"500x600+{x}+{y}")
        
        form_frame = tk.Frame(edit_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        header_label = tk.Label(form_frame, text="Edit Enrollee Information", font=("Arial", 16, "bold"), bg="white")
        header_label.pack(pady=10)
        
        # CREATE NOTEBOOK
        notebook = ttk.Notebook(form_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # ==================== BASIC INFO TAB ====================
        basic_tab = tk.Frame(notebook, bg="white")
        notebook.add(basic_tab, text="Basic Information")
        
        fields_frame = tk.Frame(basic_tab, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        tk.Label(fields_frame, text="Username:", bg="white", anchor="w").pack(fill=tk.X)
        username_entry = tk.Entry(fields_frame, font=("Arial", 11))
        username_entry.insert(0, username)
        username_entry.configure(state="readonly")
        username_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(fields_frame, text="Full Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.insert(0, name)
        name_entry.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(fields_frame, text="Student Type:", bg="white", anchor="w").pack(fill=tk.X)
        type_var = tk.StringVar(value=student_type)
        type_frame = tk.Frame(fields_frame, bg="white")
        type_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Radiobutton(type_frame, text="New Student", variable=type_var, value="New", bg="white").pack(side=tk.LEFT, padx=(0, 20))
        tk.Radiobutton(type_frame, text="Old Student", variable=type_var, value="Old", bg="white").pack(side=tk.LEFT)
        
        tk.Label(fields_frame, text="LRN:", bg="white", anchor="w").pack(fill=tk.X)
        lrn_entry = tk.Entry(fields_frame, font=("Arial", 11))
        if lrn:
            lrn_entry.insert(0, lrn)
        lrn_entry.pack(fill=tk.X, pady=(0, 10))
        
        # STRAND DROPDOWN
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_var = tk.StringVar()
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var)
        strand_dropdown['values'] = [strand[1] for strand in strands]
        if strand_id:
            for i, strand in enumerate(strands):
                if strand[0] == strand_id:
                    strand_dropdown.current(i)
                    break
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        
        # SECTION DROPDOWN
        tk.Label(fields_frame, text="Section:", bg="white", anchor="w").pack(fill=tk.X)
        section_var = tk.StringVar()
        section_dropdown = ttk.Combobox(fields_frame, textvariable=section_var)
        if strand_id:
            sections = self.db.get_sections_by_strand(strand_id)
            section_dropdown['values'] = [""] + [sec[1] for sec in sections]
            if section_id:
                for i, section in enumerate(sections):
                    if section[0] == section_id:
                        section_dropdown.current(i + 1)
                        break
        section_dropdown.pack(fill=tk.X, pady=(0, 10))
        
        # DEFINE update_sections FUNCTION
        def update_sections(*args):
            selected_strand_id = None
            for strand in strands:
                if strand[1] == strand_var.get():
                    selected_strand_id = strand[0]
                    break
            if selected_strand_id:
                sections = self.db.get_sections_by_strand(selected_strand_id)
                section_dropdown['values'] = [""] + [sec[1] for sec in sections]
                section_dropdown.current(0)
            else:
                section_dropdown['values'] = [""]
        
        # STATUS DROPDOWN
        tk.Label(fields_frame, text="Status:", bg="white", anchor="w").pack(fill=tk.X)
        status_var = tk.StringVar(value=status)
        status_dropdown = ttk.Combobox(fields_frame, textvariable=status_var)
        status_dropdown['values'] = ["Pending", "Confirmed", "Rejected"]
        for i, stat in enumerate(["Pending", "Confirmed", "Rejected"]):
            if stat == status:
                status_dropdown.current(i)
                break
        status_dropdown.pack(fill=tk.X, pady=(0, 10))
        
        requirements_var = tk.BooleanVar(value=requirements_complete)
        tk.Checkbutton(fields_frame, text="Requirements Complete", variable=requirements_var, bg="white").pack(fill=tk.X, pady=(0, 10))
        
        # ==================== SCHEDULE TAB ====================
        schedule_tab = tk.Frame(notebook, bg="white")
        notebook.add(schedule_tab, text="Schedule Assignment")
        
        schedule_frame = tk.Frame(schedule_tab, bg="white")
        schedule_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(schedule_frame, text="Assign Class Schedule", font=("Arial", 12, "bold"), bg="white").pack(pady=10)
        
        schedule_columns = ("Subject", "Section", "Day", "Start Time", "End Time", "Status")
        schedule_tree = ttk.Treeview(schedule_frame, columns=schedule_columns, show="headings", height=10)
        for col in schedule_columns:
            schedule_tree.heading(col, text=col)
            schedule_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(schedule_frame, orient="vertical", command=schedule_tree.yview)
        schedule_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        schedule_tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # DEFINE load_schedules FUNCTION
        def load_schedules(*args):
            selected_strand = strand_var.get()
            selected_section = section_var.get()
            
            for item in schedule_tree.get_children():
                schedule_tree.delete(item)
            
            current_strand_id = None
            all_strands = self.db.get_all_strands()
            for s in all_strands:
                if s[1] == selected_strand:
                    current_strand_id = s[0]
                    break
            
            current_section_id = None
            if selected_section and current_strand_id:
                sections = self.db.get_sections_by_strand(current_strand_id)
                for sec in sections:
                    if sec[1] == selected_section:
                        current_section_id = sec[0]
                        break
            
            if not current_section_id and section_id:
                current_section_id = section_id
            
            if current_section_id:
                try:
                    schedules = self.db.get_schedules_by_section(current_section_id)
                    enrollment = self.db.get_student_enrollment(id)
                    enrolled_schedule_ids = []
                    if enrollment:
                        enrollment_id = enrollment[0]
                        enrolled_subjects = self.db.get_enrollment_subjects(enrollment_id)
                        enrolled_schedule_ids = [sub[3] if len(sub) > 3 else sub[2] for sub in enrolled_subjects]
                    
                    for schedule in schedules:
                        schedule_id = schedule[0]
                        if len(schedule) > 7:
                            subject_code = schedule[7] if schedule[7] else "N/A"
                            subject_name = schedule[6] if schedule[6] else "N/A"
                        else:
                            subject_code = "N/A"
                            subject_name = "N/A"
                        
                        day = schedule[3] if len(schedule) > 3 else "N/A"
                        start_time = schedule[4] if len(schedule) > 4 else "N/A"
                        end_time = schedule[5] if len(schedule) > 5 else "N/A"
                        status_text = "Enrolled" if schedule_id in enrolled_schedule_ids else "Available"
                        
                        schedule_tree.insert("", tk.END, values=(
                            f"{subject_code} - {subject_name}", 
                            selected_section if selected_section else section_name, 
                            day, 
                            start_time, 
                            end_time, 
                            status_text
                        ))
                    
                    if not schedules:
                        schedule_tree.insert("", tk.END, values=("No schedules available", "", "", "", "", ""))
                except Exception as e:
                    print(f"Error loading schedules: {e}")
                    schedule_tree.insert("", tk.END, values=(f"Error: {str(e)}", "", "", "", "", ""))
            else:
                schedule_tree.insert("", tk.END, values=("Select a section to view schedules", "", "", "", "", ""))
        
        # DEFINE toggle_enrollment FUNCTION
        def toggle_enrollment():
            selection = schedule_tree.selection()
            if not selection:
                messagebox.showwarning("No Selection", "Please select a schedule to toggle.")
                return
            item = schedule_tree.item(selection[0])
            values = item['values']
            current_status = values[5]
            if current_status == "Available":
                schedule_tree.set(selection[0], "Status", "Enrolled")
            elif current_status == "Enrolled":
                schedule_tree.set(selection[0], "Status", "Available")
        
        toggle_button = tk.Button(schedule_frame, text="Toggle Enrollment", font=("Arial", 10), bg="#3498db", fg="white", command=toggle_enrollment)
        toggle_button.pack(pady=10)
        
        # ==================== BIND TRACES ====================
        strand_var.trace("w", update_sections)
        strand_var.trace("w", load_schedules)
        section_var.trace("w", load_schedules)
        
        # Initial load
        if strand_id:
            load_schedules()
        
        # ==================== BUTTONS ====================
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10, side=tk.BOTTOM)
        
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 11), bg="#e74c3c", fg="white", command=edit_window.destroy, padx=20, pady=8)
        cancel_button.pack(side=tk.LEFT, padx=10)
        
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 11), bg="#27ae60", fg="white", padx=20, pady=8,
                            command=lambda: self.save_enrollee_changes(id, user_id, name_entry.get(), type_var.get(), 
        lrn_entry.get(), strand_var.get(), section_var.get(), 
        status_var.get(), requirements_var.get(), 
        schedule_tree, edit_window, detail_window))
        save_button.pack(side=tk.RIGHT, padx=10)
        # Define functions AFTER schedule_tree is created
    def load_schedules(*args):
        selected_strand = strand_var.get()
        selected_section = section_var.get()
        
        # Clear existing items
        for item in schedule_tree.get_children():
            schedule_tree.delete(item)
        
        # Get strand ID
        current_strand_id = None
        all_strands = self.db.get_all_strands()
        for s in all_strands:
            if s[1] == selected_strand:
                current_strand_id = s[0]
                break
        
        # Get section ID
        current_section_id = None
        if selected_section and current_strand_id:
            sections = self.db.get_sections_by_strand(current_strand_id)
            for sec in sections:
                if sec[1] == selected_section:
                    current_section_id = sec[0]
                    break
        
        # If no section selected but student has one, use student's section
        if not current_section_id and section_id:
            current_section_id = section_id
        
        # Load schedules if section is available
        if current_section_id:
            try:
                schedules = self.db.get_schedules_by_section(current_section_id)
                
                # Get enrolled schedules for this student
                enrollment = self.db.get_student_enrollment(id)
                enrolled_schedule_ids = []
                if enrollment:
                    enrollment_id = enrollment[0]
                    enrolled_subjects = self.db.get_enrollment_subjects(enrollment_id)
                    # Check the structure of enrolled_subjects to get correct index
                    enrolled_schedule_ids = [sub[3] if len(sub) > 3 else sub[2] for sub in enrolled_subjects]
                
                # Display schedules
                for schedule in schedules:
                    schedule_id = schedule[0]
                    
                    # Handle different possible structures
                    if len(schedule) > 7:
                        subject_code = schedule[7] if schedule[7] else "N/A"
                        subject_name = schedule[6] if schedule[6] else "N/A"
                    else:
                        subject_code = "N/A"
                        subject_name = "N/A"
                    
                    day = schedule[3] if len(schedule) > 3 else "N/A"
                    start_time = schedule[4] if len(schedule) > 4 else "N/A"
                    end_time = schedule[5] if len(schedule) > 5 else "N/A"
                    
                    status_text = "Enrolled" if schedule_id in enrolled_schedule_ids else "Available"
                    
                    schedule_tree.insert("", tk.END, values=(
                        f"{subject_code} - {subject_name}", 
                        selected_section if selected_section else section_name, 
                        day, 
                        start_time, 
                        end_time, 
                        status_text
                    ))
                
                # If no schedules found
                if not schedules:
                    schedule_tree.insert("", tk.END, values=(
                        "No schedules available", "", "", "", "", ""
                    ))
            except Exception as e:
                print(f"Error loading schedules: {e}")
                schedule_tree.insert("", tk.END, values=(
                    f"Error: {str(e)}", "", "", "", "", ""
                ))
        else:
            # No section selected
            schedule_tree.insert("", tk.END, values=(
                "Select a section to view schedules", "", "", "", "", ""
            ))
            
        def toggle_enrollment():
            selection = schedule_tree.selection()
            if not selection:
                return
            item = schedule_tree.item(selection[0])
            values = item['values']
            current_status = values[5]
            if current_status == "Available":
                schedule_tree.set(selection[0], "Status", "Enrolled")
            else:
                schedule_tree.set(selection[0], "Status", "Available")
        
        
        strand_var.trace("w", load_schedules)
        section_var.trace("w", load_schedules)
        
        
        toggle_button = tk.Button(schedule_frame, text="Toggle Enrollment", font=("Arial", 10), bg="#3498db", fg="white", command=toggle_enrollment)
        toggle_button.pack(pady=10)
        
        
        load_schedules()
        
        
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=20)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 11), bg="#e74c3c", fg="white", command=edit_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 11), bg="#27ae60", fg="white", 
                            command=lambda: self.save_enrollee_changes(id, user_id, name_entry.get(), type_var.get(), 
            lrn_entry.get(), strand_var.get(), section_var.get(), 
            status_var.get(), requirements_var.get(), 
            schedule_tree, edit_window, detail_window))
        save_button.pack(side=tk.RIGHT)
    def save_enrollee_changes(self, student_id, user_id, name, student_type, lrn, strand_name, section_name, status, requirements_complete, schedule_tree, edit_window, detail_window=None):
        try:
            
            strand_id = None
            if strand_name:  
                strands = self.db.get_all_strands()
                for strand in strands:
                    if strand[1] == strand_name:
                        strand_id = strand[0]
                        break
            
            
            if not strand_id:
                messagebox.showerror("Error", "Please select a strand.")
                return
            
            section_id = None
            auto_assigned = False
            
            
            if section_name and section_name != "Not Assigned" and section_name != "":
                sections = self.db.get_sections_by_strand(strand_id)
                for section in sections:
                    if section[1] == section_name:
                        section_id = section[0]
                        break
            
            # Auto-assign section if strand selected but no section
            if not section_id:
                section_id = self.auto_assign_section(strand_id, student_id)
                if section_id:
                    auto_assigned = True
                else:
                    messagebox.showerror("Error", "Could not assign section. Please select manually or create new sections.")
                    return
            
            # Update enrollee in database
            if self.db.update_enrollee(student_id, user_id, name, student_type, lrn, strand_id, section_id, status, requirements_complete):
                # Get or create enrollment
                enrollment = self.db.get_student_enrollment(student_id)
                if not enrollment:
                    academic_year = "2024-2025"
                    semester = "First"
                    enrollment_id = self.db.create_enrollment(student_id, academic_year, semester)
                else:
                    enrollment_id = enrollment[0]
                
                # Handle schedule assignment
                selected_schedules = []
                for item in schedule_tree.get_children():
                    values = schedule_tree.item(item)['values']
                    if len(values) >= 6 and values[5] == "Enrolled":
                        subject_info = values[0].split(" - ")
                        if len(subject_info) >= 2:
                            subject_code = subject_info[0]
                            day = values[2]
                            start_time = values[3]
                            end_time = values[4]
                            schedule = self.db.get_schedule_by_details(subject_code, day, start_time, end_time)
                            if schedule:
                                if not self.db.check_schedule_conflict(schedule[0], student_id):
                                    selected_schedules.append(schedule)
                                else:
                                    messagebox.showwarning("Schedule Conflict", f"Schedule conflict detected for {subject_code}. This schedule will be skipped.")
                
                # Auto-assign schedules if section was auto-assigned
                if auto_assigned:
                    selected_schedules = self.auto_assign_schedules(section_id, student_id)
                
                if self.db.update_enrollment_subjects(enrollment_id, selected_schedules):
                    # Get section name for display
                    sections = self.db.get_all_sections()
                    section_name_display = ""
                    for sec in sections:
                        if sec[0] == section_id:
                            section_name_display = sec[1]
                            break
                    
                    success_msg = "Enrollee information and schedules updated successfully"
                    if auto_assigned:
                        success_msg += f"\n\nAuto-assigned to section: {section_name_display}"
                    
                    messagebox.showinfo("Success", success_msg)
                    
                    # Close windows
                    edit_window.destroy()
                    if detail_window:
                        detail_window.destroy()
                    
                    # Refresh the current page
                    if self.frames["manage_enrollees"].winfo_ismapped():
                        self.show_manage_enrollees_page()
                    elif self.frames["enrollees"].winfo_ismapped():
                        self.show_enrollees_page()
                    elif self.frames["dashboard"].winfo_ismapped():
                        self.show_dashboard_page()
                else:
                    messagebox.showerror("Error", "Failed to update schedules")
            else:
                messagebox.showerror("Error", "Failed to update enrollee information")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def auto_assign_section(self, strand_id, student_id):
        """
        Auto-assign student to a section based on availability.
        Returns section_id if successful, None otherwise.
        """
        try:
            # Get all sections for this strand
            sections = self.db.get_sections_by_strand(strand_id)
            
            if not sections:
                messagebox.showwarning("No Sections", "No sections available for this strand. Please create sections first.")
                return None
            
            # Sort sections by name to maintain consistent assignment order
            sections = sorted(sections, key=lambda x: x[1])
            
            # Check each section for availability
            for section in sections:
                section_id = section[0]
                section_name = section[1]
                max_students = section[2]
                
                # Count current students in this section
                current_count = self.db.count_students_in_section(section_id)
                
                # If section has space, assign student here
                if current_count < max_students:
                    return section_id
            
            # If all sections are full, show warning
            messagebox.showwarning("Sections Full", 
                "All sections for this strand are full. Please increase section capacity or create a new section.")
            return None
            
        except Exception as e:
            print(f"Error auto-assigning section: {e}")
            return None
    
    def auto_assign_schedules(self, section_id, student_id):
        """
        Auto-assign all schedules for a section to the student.
        Returns list of schedule objects.
        """
        try:
            # Get all schedules for this section
            schedules = self.db.get_schedules_by_section(section_id)
            
            valid_schedules = []
            for schedule in schedules:
                schedule_id = schedule[0]
                # Check for conflicts
                if not self.db.check_schedule_conflict(schedule_id, student_id):
                    valid_schedules.append(schedule)
                else:
                    subject_code = schedule[7]
                    print(f"Schedule conflict detected for {subject_code}, skipping...")
            
            return valid_schedules
            
        except Exception as e:
            print(f"Error auto-assigning schedules: {e}")
            return []

    def load_schedules(self, student_id, section_id, schedule_tree):
        for item in schedule_tree.get_children():
            schedule_tree.delete(item)
        schedules = self.db.get_available_schedules_for_student(student_id, section_id)
        enrollment = self.db.get_student_enrollment(student_id)
        enrolled_schedule_ids = []
        if enrollment:
            enrollment_id = enrollment[0]
            enrolled_subjects = self.db.get_enrollment_subjects(enrollment_id)
            enrolled_schedule_ids = [sub[2] for sub in enrolled_subjects]
        for schedule in schedules:
            schedule_id = schedule[0]
            subject_name = schedule[7]
            subject_code = schedule[8]
            section_name = schedule[9]
            day = schedule[3]
            start_time = schedule[4]
            end_time = schedule[5]
            status = "Enrolled" if schedule_id in enrolled_schedule_ids else "Available"
            schedule_tree.insert("", tk.END, values=(f"{subject_code} - {subject_name}", section_name, day, start_time, end_time, status))

    def refresh_current_page(self):
        if self.frames["enrollees"].winfo_viewable():
            self.show_enrollees_page()
        elif self.frames["manage_enrollees"].winfo_viewable():
            self.show_manage_enrollees_page()
        elif self.frames["confirm_enrollees"].winfo_viewable():
            self.show_confirm_enrollees_page()

    def show_confirm_enrollees_page(self):
        self.show_frame("confirm_enrollees")
        for widget in self.frames["confirm_enrollees"].winfo_children():
            widget.destroy()
        header_frame = tk.Frame(self.frames["confirm_enrollees"], bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        header_label = tk.Label(header_frame, text="Confirm Enrollees", font=("Segoe UI", 16, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        refresh_button = tk.Button(header_frame, text="Refresh", font=("Segoe UI", 11), bg="#3498db", fg="white", command=self.show_confirm_enrollees_page)
        refresh_button.pack(side=tk.RIGHT)
        table_frame = tk.Frame(self.frames["confirm_enrollees"], bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        columns = ("ID", "Name", "Student Type", "Strand", "Requirements", "Action")
        enrollees_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            enrollees_tree.heading(col, text=col)
            enrollees_tree.column(col, width=100 if col not in ["Name", "Action"] else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=enrollees_tree.yview)
        enrollees_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        enrollees_tree.pack(fill=tk.BOTH, expand=True)
        self.load_pending_enrollees(enrollees_tree)
        enrollees_tree.bind("<ButtonRelease-1>", lambda event: self.handle_confirm_action_click(event, enrollees_tree))

    def load_pending_enrollees(self, tree_view):
        for i in tree_view.get_children():
            tree_view.delete(i)
        enrollees = self.db.get_all_enrollees("Pending")
        for enrollee in enrollees:
            (id, user_id, student_type, lrn, strand_id, section_id, status, requirements_complete, name, username, strand_code, section_name) = enrollee
            tree_view.insert("", tk.END, values=(id, name, student_type, strand_code or "Not Assigned", "Complete" if requirements_complete else "Incomplete", "Confirm | Reject | View"))

    def handle_confirm_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#6":
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        enrollee_id = tree_view.item(item, "values")[0]
        cell_box = tree_view.bbox(item, "#6")
        if not cell_box:
            return
        relative_x = event.x - cell_box[0]
        if relative_x < 60:
            self.confirm_enrollee(enrollee_id, tree_view)
        elif relative_x < 120:
            self.reject_enrollee(enrollee_id, tree_view)
        else:
            self.view_enrollee_for_confirmation(enrollee_id)

    def confirm_enrollee(self, enrollee_id, tree_view):
        if messagebox.askyesno("Confirm Enrollee", "Are you sure you want to confirm this enrollee?"):
            self.db.update_student_status(enrollee_id, "Confirmed")
            messagebox.showinfo("Success", "Enrollee has been confirmed.")
            self.load_pending_enrollees(tree_view)
            if self.frames.get("dashboard").winfo_viewable():
                self.show_dashboard_page()

    def reject_enrollee(self, enrollee_id, tree_view):
        if messagebox.askyesno("Reject Enrollee", "Are you sure you want to reject this enrollee?"):
            self.db.update_student_status(enrollee_id, "Rejected")
            messagebox.showinfo("Success", "Enrollee has been rejected.")
            self.load_pending_enrollees(tree_view)
            if self.frames.get("dashboard").winfo_viewable():
                self.show_dashboard_page()

    def view_enrollee_for_confirmation(self, enrollee_id):
        enrollee = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        if not enrollee:
            messagebox.showerror("Error", "Enrollee not found.")
            return
        self.view_enrollee_details(enrollee)  # Pass the full tuple, not just the ID

    def show_subjects_page(self):
        enrollee = None
        for e in self.db.get_all_enrollees():
            if str(e[0]) == str(enrollee_id):
                enrollee = e
                break
        if not enrollee:
            messagebox.showerror("Error", "Enrollee not found.")
            return
        self.view_enrollee_details(enrollee_id)

    def show_subjects_page(self):
        self.show_frame("subjects")
        for widget in self.frames["subjects"].winfo_children():
            widget.destroy()
        notebook = ttk.Notebook(self.frames["subjects"])
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        strands_tab = tk.Frame(notebook, bg="#f5f7fa")
        notebook.add(strands_tab, text="Strands")
        subjects_tab = tk.Frame(notebook, bg="#f5f7fa")
        notebook.add(subjects_tab, text="Subjects")
        sections_tab = tk.Frame(notebook, bg="#f5f7fa")
        notebook.add(sections_tab, text="Sections")
        schedules_tab = tk.Frame(notebook, bg="#f5f7fa")
        notebook.add(schedules_tab, text="Schedules")
        self.configure_strands_tab(strands_tab)
        self.configure_subjects_tab(subjects_tab)
        self.configure_sections_tab(sections_tab)
        self.configure_schedules_tab(schedules_tab)

    def configure_strands_tab(self, tab_frame):
        header_frame = tk.Frame(tab_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=10)
        header_label = tk.Label(header_frame, text="Manage Strands", font=("Segoe UI", 14, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        add_button = tk.Button(header_frame, text="Add Strand", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=self.add_strand)
        add_button.pack(side=tk.RIGHT)
        table_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        columns = ("ID", "Code", "Name", "Description", "Actions")
        strands_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            strands_tree.heading(col, text=col)
            strands_tree.column(col, width=80 if col == "ID" else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=strands_tree.yview)
        strands_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        strands_tree.pack(fill=tk.BOTH, expand=True)
        strands = self.db.get_all_strands()
        for strand in strands:
            strand_id, code, name, description = strand
            strands_tree.insert("", tk.END, values=(strand_id, code, name, description or "", "Edit | Delete"))
        strands_tree.bind("<ButtonRelease-1>", lambda event: self.handle_strand_action_click(event, strands_tree))

    def handle_strand_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#5":
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        values = tree_view.item(item, "values")
        strand_id = values[0]
        cell_box = tree_view.bbox(item, "#5")
        if not cell_box:
            return
        relative_x = event.x - cell_box[0]
        if relative_x < 50:
            self.edit_strand(strand_id, values, tree_view)
        else:
            self.delete_strand(strand_id, tree_view)

    def add_strand(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Strand")
        add_window.geometry("400x300")
        add_window.minsize(400, 300)
        screen_width = add_window.winfo_screenwidth()
        screen_height = add_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 300) // 2
        add_window.geometry(f"400x300+{x}+{y}")
        form_frame = tk.Frame(add_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Add New Strand", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Strand Code:", bg="white", anchor="w").pack(fill=tk.X)
        code_entry = tk.Entry(fields_frame, font=("Arial", 11))
        code_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Description:", bg="white", anchor="w").pack(fill=tk.X)
        desc_entry = tk.Entry(fields_frame, font=("Arial", 11))
        desc_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=add_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_strand(code_entry.get(), name_entry.get(), desc_entry.get(), add_window))
        save_button.pack(side=tk.RIGHT)

    def save_strand(self, code, name, description, window):
        if not code or not name:
            messagebox.showerror("Error", "Strand code and name are required.")
            return
        if self.db.add_strand(code, name, description):
            messagebox.showinfo("Success", f"Strand {code} added successfully.")
            window.destroy()
            self.show_subjects_page()
        else:
            messagebox.showerror("Error", f"Failed to add strand {code}. Code may already exist.")

    def update_strand(self, strand_id, code, name, description, window):
        if not code or not name:
            messagebox.showerror("Error", "Strand code and name are required.")
            return
        if self.db.update_strand(strand_id, code, name, description):
            messagebox.showinfo("Success", f"Strand {code} updated successfully.")
            window.destroy()
            self.show_subjects_page()
        else:
            messagebox.showerror("Error", f"Failed to update strand {code}. Code may already exist.")

    def delete_strand(self, strand_id, tree_view):
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this strand? This will only work if there are no related subjects, sections, or students."):
            success, message = self.db.delete_strand(strand_id)
            if success:
                messagebox.showinfo("Success", message)
                self.show_subjects_page()
            else:
                messagebox.showerror("Error", message)

    def edit_strand(self, strand_id, values, tree_view):
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Strand")
        edit_window.geometry("400x300")
        edit_window.minsize(400, 300)
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 300) // 2
        edit_window.geometry(f"400x300+{x}+{y}")
        form_frame = tk.Frame(edit_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Edit Strand", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Strand Code:", bg="white", anchor="w").pack(fill=tk.X)
        code_entry = tk.Entry(fields_frame, font=("Arial", 11))
        code_entry.insert(0, values[1])
        code_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.insert(0, values[2])
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Description:", bg="white", anchor="w").pack(fill=tk.X)
        desc_entry = tk.Entry(fields_frame, font=("Arial", 11))
        desc_entry.insert(0, values[3])
        desc_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=edit_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_strand_changes(strand_id, code_entry.get(), name_entry.get(), desc_entry.get(), edit_window, tree_view))
        save_button.pack(side=tk.RIGHT)

    def save_strand_changes(self, strand_id, code, name, description, window, tree_view):
        if not code or not name:
            messagebox.showerror("Error", "Strand code and name are required.")
            return
        if self.db.update_strand(strand_id, code, name, description):
            messagebox.showinfo("Success", f"Strand {code} updated successfully.")
            window.destroy()
            for item in tree_view.get_children():
                tree_view.delete(item)
            strands = self.db.get_all_strands()
            for strand in strands:
                s_id, s_code, s_name, s_desc = strand
                tree_view.insert("", tk.END, values=(s_id, s_code, s_name, s_desc or "", "Edit | Delete"))
        else:
            messagebox.showerror("Error", f"Failed to update strand {code}. Code may already exist.")

    def configure_subjects_tab(self, tab_frame):
        header_frame = tk.Frame(tab_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=10)
        header_label = tk.Label(header_frame, text="Manage Subjects", font=("Segoe UI", 14, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        add_button = tk.Button(header_frame, text="Add Subject", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=self.add_subject)
        add_button.pack(side=tk.RIGHT)
        filter_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        filter_frame.pack(fill=tk.X, pady=10)
        tk.Label(filter_frame, text="Filter by Strand:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        strands = self.db.get_all_strands()
        strand_options = ["All"] + [strand[1] for strand in strands]
        strand_var = tk.StringVar(value="All")
        strand_menu = ttk.Combobox(filter_frame, textvariable=strand_var, values=strand_options, width=20)
        strand_menu.pack(side=tk.LEFT)
        apply_button = tk.Button(filter_frame, text="Apply", font=("Segoe UI", 10), bg="#3498db", fg="white", command=lambda: self.filter_subjects(strand_var.get(), subjects_tree))
        apply_button.pack(side=tk.LEFT, padx=10)
        table_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        columns = ("ID", "Code", "Name", "Strand", "Units", "Actions")
        subjects_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            subjects_tree.heading(col, text=col)
            subjects_tree.column(col, width=80 if col in ["ID", "Units"] else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=subjects_tree.yview)
        subjects_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        subjects_tree.pack(fill=tk.BOTH, expand=True)
        for item in subjects_tree.get_children():
            subjects_tree.delete(item)
        subjects = self.db.get_all_subjects()
        for subject in subjects:
            subject_id, code, name, strand_id, desc, units, strand_code = subject
            subjects_tree.insert("", tk.END, values=(subject_id, code, name, strand_code or "All", units, "Edit | Delete"))
        subjects_tree.bind("<ButtonRelease-1>", lambda event: self.handle_subject_action_click(event, subjects_tree))

    def filter_subjects(self, strand_name, tree_view):
        for item in tree_view.get_children():
            tree_view.delete(item)
        strand_id = None
        if strand_name != "All":
            strands = self.db.get_all_strands()
            for strand in strands:
                if strand[1] == strand_name:
                    strand_id = strand[0]
                    break
        subjects = self.db.get_all_subjects(strand_id)
        for subject in subjects:
            subject_id, code, name, s_strand_id, desc, units, strand_code = subject
            tree_view.insert("", tk.END, values=(subject_id, code, name, strand_code or "All", units, "Edit | Delete"))

    def add_subject(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Subject")
        add_window.geometry("400x350")
        add_window.minsize(400, 350)
        screen_width = add_window.winfo_screenwidth()
        screen_height = add_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 350) // 2
        add_window.geometry(f"400x350+{x}+{y}")
        form_frame = tk.Frame(add_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Add New Subject", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Subject Code:", bg="white", anchor="w").pack(fill=tk.X)
        code_entry = tk.Entry(fields_frame, font=("Arial", 11))
        code_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Subject Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_options = ["General (All Strands)"] + [strand[1] for strand in strands]
        strand_var = tk.StringVar(value=strand_options[0])
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var, values=strand_options)
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Units:", bg="white", anchor="w").pack(fill=tk.X)
        units_var = tk.StringVar(value="3")
        units_entry = tk.Spinbox(fields_frame, from_=1, to=6, textvariable=units_var, font=("Arial", 11))
        units_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Description (optional):", bg="white", anchor="w").pack(fill=tk.X)
        desc_entry = tk.Entry(fields_frame, font=("Arial", 11))
        desc_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=add_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_subject(code_entry.get(), name_entry.get(), strand_var.get(), units_var.get(), desc_entry.get(), add_window))
        save_button.pack(side=tk.RIGHT)

    def save_subject(self, code, name, strand, units, description, window):
        if not code or not name:
            messagebox.showerror("Error", "Subject code and name are required.")
            return
        try:
            units = int(units)
        except ValueError:
            messagebox.showerror("Error", "Units must be a number.")
            return
        strand_id = None
        if strand != "General (All Strands)":
            strands = self.db.get_all_strands()
            for s in strands:
                if s[1] == strand:
                    strand_id = s[0]
                    break
        if self.db.add_subject(code, name, strand_id, description, units):
            messagebox.showinfo("Success", f"Subject {code} added successfully.")
            window.destroy()
            self.show_subjects_page()
        else:
            messagebox.showerror("Error", f"Failed to add subject {code}. Code may already exist.")

    def handle_subject_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#6":
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        values = tree_view.item(item, "values")
        subject_id = values[0]
        cell_box = tree_view.bbox(item, "#6")
        if not cell_box:
            return
        relative_x = event.x - cell_box[0]
        if relative_x < 50:
            self.edit_subject(subject_id, values, tree_view)
        else:
            self.delete_subject(subject_id, tree_view)

    def edit_subject(self, subject_id, values, tree_view):
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Subject")
        edit_window.geometry("400x350")
        edit_window.minsize(400, 350)
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 350) // 2
        edit_window.geometry(f"400x350+{x}+{y}")
        form_frame = tk.Frame(edit_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Edit Subject", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Subject Code:", bg="white", anchor="w").pack(fill=tk.X)
        code_entry = tk.Entry(fields_frame, font=("Arial", 11))
        code_entry.insert(0, values[1])
        code_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Subject Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.insert(0, values[2])
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_options = ["General (All Strands)"] + [strand[1] for strand in strands]
        strand_var = tk.StringVar()
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var, values=strand_options)
        if values[3] == "All":
            strand_dropdown.current(0)
        else:
            for i, strand in enumerate(strands):
                if strand[1] == values[3]:
                    strand_dropdown.current(i + 1)
                    break
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Units:", bg="white", anchor="w").pack(fill=tk.X)
        units_var = tk.StringVar(value=values[4])
        units_entry = tk.Spinbox(fields_frame, from_=1, to=6, textvariable=units_var, font=("Arial", 11))
        units_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Description (optional):", bg="white", anchor="w").pack(fill=tk.X)
        desc_entry = tk.Entry(fields_frame, font=("Arial", 11))
        desc_entry.insert(0, values[5])
        desc_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=edit_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_subject_changes(subject_id, code_entry.get(), name_entry.get(), strand_var.get(), units_var.get(), desc_entry.get(), edit_window, tree_view))
        save_button.pack(side=tk.RIGHT)

    def save_subject_changes(self, subject_id, code, name, strand, units, description, window, tree_view):
        if not code or not name:
            messagebox.showerror("Error", "Subject code and name are required.")
            return
        try:
            units = int(units)
        except ValueError:
            messagebox.showerror("Error", "Units must be a number.")
            return
        strand_id = None
        if strand != "General (All Strands)":
            strands = self.db.get_all_strands()
            for s in strands:
                if s[1] == strand:
                    strand_id = s[0]
                    break
        if self.db.update_subject(subject_id, code, name, strand_id, description, units):
            messagebox.showinfo("Success", f"Subject {code} updated successfully.")
            window.destroy()
            for item in tree_view.get_children():
                tree_view.delete(item)
            subjects = self.db.get_all_subjects()
            for subject in subjects:
                s_id, s_code, s_name, s_strand_id, s_desc, s_units, s_strand_code = subject
                tree_view.insert("", tk.END, values=(s_id, s_code, s_name, s_strand_code or "All", s_units, "Edit | Delete"))
        else:
            messagebox.showerror("Error", f"Failed to update subject {code}. Code may already exist.")

    def delete_subject(self, subject_id, tree_view):
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this subject? This will only work if there are no related schedules."):
            success, message = self.db.delete_subject(subject_id)
            if success:
                messagebox.showinfo("Success", message)
                self.show_subjects_page()
            else:
                messagebox.showerror("Error", message)

    def configure_sections_tab(self, tab_frame):
        header_frame = tk.Frame(tab_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=10)
        header_label = tk.Label(header_frame, text="Manage Sections", font=("Segoe UI", 14, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        add_button = tk.Button(header_frame, text="Add Section", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=self.add_section)
        add_button.pack(side=tk.RIGHT)
        filter_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        filter_frame.pack(fill=tk.X, pady=10)
        tk.Label(filter_frame, text="Filter by Strand:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        strands = self.db.get_all_strands()
        strand_options = ["All"] + [strand[1] for strand in strands]
        strand_var = tk.StringVar(value="All")
        strand_menu = ttk.Combobox(filter_frame, textvariable=strand_var, values=strand_options, width=20)
        strand_menu.pack(side=tk.LEFT)
        apply_button = tk.Button(filter_frame, text="Apply", font=("Segoe UI", 10), bg="#3498db", fg="white", command=lambda: messagebox.showinfo("Filter", "Filter functionality would be implemented here."))
        apply_button.pack(side=tk.LEFT, padx=10)
        table_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        columns = ("ID", "Name", "Strand", "Max Students", "Actions")
        sections_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            sections_tree.heading(col, text=col)
            sections_tree.column(col, width=80 if col in ["ID", "Max Students"] else 150)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=sections_tree.yview)
        sections_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        sections_tree.pack(fill=tk.BOTH, expand=True)
        for item in sections_tree.get_children():
            sections_tree.delete(item)
        sections = self.db.get_all_sections()
        for section in sections:
            section_id, name, strand_id, max_students, strand_name, strand_code = section
            sections_tree.insert("", tk.END, values=(section_id, name, strand_name, max_students, "Edit | Delete"))
        sections_tree.bind("<ButtonRelease-1>", lambda event: self.handle_section_action_click(event, sections_tree))

    def handle_section_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#5":
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        values = tree_view.item(item, "values")
        section_id = values[0]
        cell_box = tree_view.bbox(item, "#5")
        if not cell_box:
            return
        relative_x = event.x - cell_box[0]
        if relative_x < 50:
            self.edit_section(section_id, values, tree_view)
        else:
            self.delete_section(section_id, tree_view)

    def add_section(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Section")
        add_window.geometry("400x300")
        add_window.minsize(400, 300)
        screen_width = add_window.winfo_screenwidth()
        screen_height = add_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 300) // 2
        add_window.geometry(f"400x300+{x}+{y}")
        form_frame = tk.Frame(add_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Add New Section", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Section Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_options = [strand[1] for strand in strands]
        strand_var = tk.StringVar()
        if strand_options:
            strand_var.set(strand_options[0])
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var, values=strand_options)
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Max Students:", bg="white", anchor="w").pack(fill=tk.X)
        max_students_var = tk.StringVar(value="40")
        max_students_entry = tk.Spinbox(fields_frame, from_=20, to=60, textvariable=max_students_var, font=("Arial", 11))
        max_students_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=add_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_section(name_entry.get(), strand_var.get(), max_students_var.get(), add_window))
        save_button.pack(side=tk.RIGHT)

    def save_section(self, name, strand, max_students, window):
        if not name or not strand:
            messagebox.showerror("Error", "Section name and strand are required.")
            return
        try:
            max_students = int(max_students)
        except ValueError:
            messagebox.showerror("Error", "Max students must be a number.")
            return
        strand_id = None
        strands = self.db.get_all_strands()
        for s in strands:
            if s[1] == strand:
                strand_id = s[0]
                break
        if not strand_id:
            messagebox.showerror("Error", "Selected strand not found.")
            return
        if self.db.add_section(name, strand_id, max_students):
            messagebox.showinfo("Success", f"Section {name} added successfully.")
            window.destroy()
            self.show_subjects_page()
        else:
            messagebox.showerror("Error", f"Failed to add section {name}.")

    def edit_section(self, section_id, values, tree_view):
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Section")
        edit_window.geometry("400x300")
        edit_window.minsize(400, 300)
        form_frame = tk.Frame(edit_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Edit Section", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Section Name:", bg="white", anchor="w").pack(fill=tk.X)
        name_entry = tk.Entry(fields_frame, font=("Arial", 11))
        name_entry.insert(0, values[1])
        name_entry.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Strand:", bg="white", anchor="w").pack(fill=tk.X)
        strands = self.db.get_all_strands()
        strand_options = [strand[1] for strand in strands]
        strand_var = tk.StringVar()
        strand_dropdown = ttk.Combobox(fields_frame, textvariable=strand_var, values=strand_options)
        current_strand = values[2]
        if current_strand in strand_options:
            strand_dropdown.set(current_strand)
        strand_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Max Students:", bg="white", anchor="w").pack(fill=tk.X)
        max_students_var = tk.StringVar(value=str(values[3]))
        max_students_entry = tk.Spinbox(fields_frame, from_=20, to=60, textvariable=max_students_var, font=("Arial", 11))
        max_students_entry.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=edit_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_section_changes(section_id, name_entry.get(), strand_var.get(), max_students_var.get(), edit_window, tree_view))
        save_button.pack(side=tk.RIGHT)

    def save_section_changes(self, section_id, name, strand, max_students, window, tree_view):
        if not name or not strand:
            messagebox.showerror("Error", "Section name and strand are required.")
            return
        try:
            max_students = int(max_students)
        except ValueError:
            messagebox.showerror("Error", "Max students must be a number.")
            return
        strand_id = None
        strands = self.db.get_all_strands()
        for s in strands:
            if s[1] == strand:
                strand_id = s[0]
                break
        if self.db.update_section(section_id, name, strand_id, max_students):
            messagebox.showinfo("Success", f"Section {name} updated successfully.")
            window.destroy()
            for item in tree_view.get_children():
                tree_view.delete(item)
            sections = self.db.get_all_sections()
            for section in sections:
                s_id, s_name, s_strand_id, s_max, s_strand_name, s_strand_code = section
                tree_view.insert("", tk.END, values=(s_id, s_name, s_strand_name, s_max, "Edit | Delete"))
        else:
            messagebox.showerror("Error", f"Failed to update section {name}.")

    def delete_section(self, section_id, tree_view):
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this section? This will only work if there are no related students or schedules."):
            success, message = self.db.delete_section(section_id)
            if success:
                messagebox.showinfo("Success", message)
                self.show_subjects_page()
            else:
                messagebox.showerror("Error", message)

    def configure_schedules_tab(self, tab_frame):
        header_frame = tk.Frame(tab_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=10)
        header_label = tk.Label(header_frame, text="Manage Schedules", font=("Segoe UI", 14, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        add_button = tk.Button(header_frame, text="Add Schedule", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=self.add_schedule)
        add_button.pack(side=tk.RIGHT)
        filter_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        filter_frame.pack(fill=tk.X, pady=10)
        tk.Label(filter_frame, text="Filter by Section:", bg="#f5f7fa", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 5))
        section_options = ["All", "STEM-A", "STEM-B", "ABM-A"]
        section_var = tk.StringVar(value="All")
        section_menu = ttk.Combobox(filter_frame, textvariable=section_var, values=section_options, width=20)
        section_menu.pack(side=tk.LEFT)
        apply_button = tk.Button(filter_frame, text="Apply", font=("Segoe UI", 10), bg="#3498db", fg="white", command=lambda: messagebox.showinfo("Filter", "Filter functionality would be implemented here."))
        apply_button.pack(side=tk.LEFT, padx=10)
        table_frame = tk.Frame(tab_frame, bg="#f5f7fa")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        columns = ("ID", "Subject", "Section", "Day", "Start Time", "End Time", "Actions")
        schedules_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            schedules_tree.heading(col, text=col)
            schedules_tree.column(col, width=80 if col == "ID" else 120)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=schedules_tree.yview)
        schedules_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        schedules_tree.pack(fill=tk.BOTH, expand=True)
        for item in schedules_tree.get_children():
            schedules_tree.delete(item)
        schedules = self.db.get_all_schedules()
        for schedule in schedules:
            schedule_id = schedule[0]
            subject_name = schedule[6]
            subject_code = schedule[7]
            section_name = schedule[8]
            day = schedule[3]
            start_time = schedule[4]
            end_time = schedule[5]
            schedules_tree.insert("", tk.END, values=(schedule_id, f"{subject_code} - {subject_name}", section_name, day, start_time, end_time, "Edit | Delete"))
        schedules_tree.bind("<ButtonRelease-1>", lambda event: self.handle_schedule_action_click(event, schedules_tree))

    def add_schedule(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Schedule")
        add_window.geometry("400x400")
        add_window.minsize(400, 400)
        screen_width = add_window.winfo_screenwidth()
        screen_height = add_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 400) // 2
        add_window.geometry(f"400x400+{x}+{y}")
        form_frame = tk.Frame(add_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Add New Schedule", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Subject:", bg="white", anchor="w").pack(fill=tk.X)
        subjects = self.db.get_all_subjects()
        subject_options = [f"{sub[1]} - {sub[2]}" for sub in subjects]
        subject_var = tk.StringVar()
        if subject_options:
            subject_var.set(subject_options[0])
        subject_dropdown = ttk.Combobox(fields_frame, textvariable=subject_var, values=subject_options)
        subject_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Section:", bg="white", anchor="w").pack(fill=tk.X)
        sections = self.db.get_all_sections()
        section_options = [f"{sec[1]} ({sec[5]})" for sec in sections]
        section_var = tk.StringVar()
        if section_options:
            section_var.set(section_options[0])
        section_dropdown = ttk.Combobox(fields_frame, textvariable=section_var, values=section_options)
        section_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Day:", bg="white", anchor="w").pack(fill=tk.X)
        day_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        day_var = tk.StringVar(value="Monday")
        day_dropdown = ttk.Combobox(fields_frame, textvariable=day_var, values=day_options)
        day_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Start Time:", bg="white", anchor="w").pack(fill=tk.X)
        time_options = ["07:00 AM", "08:00 AM", "09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM", "06:00 PM"]
        start_time_var = tk.StringVar(value="08:00 AM")
        start_time_dropdown = ttk.Combobox(fields_frame, textvariable=start_time_var, values=time_options)
        start_time_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="End Time:", bg="white", anchor="w").pack(fill=tk.X)
        end_time_var = tk.StringVar(value="10:00 AM")
        end_time_dropdown = ttk.Combobox(fields_frame, textvariable=end_time_var, values=time_options)
        end_time_dropdown.pack(fill=tk.X, pady=(0, 10))
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=add_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_schedule(subject_var.get(), section_var.get(), day_var.get(), start_time_var.get(), end_time_var.get(), add_window))
        save_button.pack(side=tk.RIGHT)

    def save_schedule(self, subject, section, day, start_time, end_time, window):
        if not subject or not section or not day or not start_time or not end_time:
            messagebox.showerror("Error", "All fields are required.")
            return
        subject_id = None
        subject_code = subject.split(" - ")[0]
        subjects = self.db.get_all_subjects()
        for sub in subjects:
            if sub[1] == subject_code:
                subject_id = sub[0]
                break
        section_id = None
        section_name = section.split(" (")[0]
        sections = self.db.get_all_sections()
        for sec in sections:
            if sec[1] == section_name:
                section_id = sec[0]
                break
        if not subject_id:
            messagebox.showerror("Error", f"Subject {subject_code} not found.")
            return
        if not section_id:
            messagebox.showerror("Error", f"Section {section_name} not found.")
            return
        success, message = self.db.add_schedule(subject_id, section_id, day, start_time, end_time)
        if success:
            messagebox.showinfo("Success", message)
            window.destroy()
            self.show_subjects_page()
        else:
            messagebox.showerror("Error", message)

    def handle_schedule_action_click(self, event, tree_view):
        region = tree_view.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = tree_view.identify_column(event.x)
        if column != "#7":
            return
        item = tree_view.identify_row(event.y)
        if not item:
            return
        values = tree_view.item(item, "values")
        schedule_id = values[0]
        cell_box = tree_view.bbox(item, "#7")
        if not cell_box:
            return
        relative_x = event.x - cell_box[0]
        if relative_x < 50:
            self.edit_schedule(schedule_id, values, tree_view)
        else:
            self.delete_schedule(schedule_id, tree_view)

    def edit_schedule(self, schedule_id, values, tree_view):
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Schedule")
        edit_window.geometry("400x400")
        edit_window.minsize(400, 400)
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 400) // 2
        edit_window.geometry(f"400x400+{x}+{y}")
        form_frame = tk.Frame(edit_window, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        header_label = tk.Label(form_frame, text="Edit Schedule", font=("Arial", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        fields_frame = tk.Frame(form_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(fields_frame, text="Subject:", bg="white", anchor="w").pack(fill=tk.X)
        subject_options = ["MATH101 - Algebra", "SCI101 - Biology", "ENG101 - English"]
        subject_var = tk.StringVar()
        if subject_options:
            subject_var.set(subject_options[0])
        subject_dropdown = ttk.Combobox(fields_frame, textvariable=subject_var, values=subject_options)
        subject_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Section:", bg="white", anchor="w").pack(fill=tk.X)
        section_options = ["STEM-A", "STEM-B", "ABM-A"]
        section_var = tk.StringVar()
        if section_options:
            section_var.set(section_options[0])
        section_dropdown = ttk.Combobox(fields_frame, textvariable=section_var, values=section_options)
        section_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Day:", bg="white", anchor="w").pack(fill=tk.X)
        day_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        day_var = tk.StringVar(value="Monday")
        day_dropdown = ttk.Combobox(fields_frame, textvariable=day_var, values=day_options)
        day_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="Start Time:", bg="white", anchor="w").pack(fill=tk.X)
        time_options = ["07:00 AM", "08:00 AM", "09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM", "06:00 PM"]
        start_time_var = tk.StringVar(value="08:00 AM")
        start_time_dropdown = ttk.Combobox(fields_frame, textvariable=start_time_var, values=time_options)
        start_time_dropdown.pack(fill=tk.X, pady=(0, 10))
        tk.Label(fields_frame, text="End Time:", bg="white", anchor="w").pack(fill=tk.X)
        end_time_var = tk.StringVar(value="10:00 AM")
        end_time_dropdown = ttk.Combobox(fields_frame, textvariable=end_time_var, values=time_options)
        end_time_dropdown.pack(fill=tk.X, pady=(0, 10))
        subject_var.set(values[1])
        section_var.set(values[2])
        day_var.set(values[3])
        start_time_var.set(values[4])
        end_time_var.set(values[5])
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=10)
        cancel_button = tk.Button(button_frame, text="Cancel", font=("Arial", 10), bg="#e74c3c", fg="white", command=edit_window.destroy)
        cancel_button.pack(side=tk.LEFT)
        save_button = tk.Button(button_frame, text="Save Changes", font=("Arial", 10), bg="#27ae60", fg="white", command=lambda: self.save_schedule_changes(schedule_id, subject_var.get(), section_var.get(), day_var.get(), start_time_var.get(), end_time_var.get(), edit_window, tree_view))
        save_button.pack(side=tk.RIGHT)

    def save_schedule_changes(self, schedule_id, subject, section, day, start_time, end_time, window, tree_view):
        if not subject or not section or not day or not start_time or not end_time:
            messagebox.showerror("Error", "All fields are required.")
            return
        subject_id = None
        section_id = None
        subject_code = subject.split(" - ")[0]
        subjects = self.db.get_all_subjects()
        for sub in subjects:
            if sub[1] == subject_code:
                subject_id = sub[0]
                break
        sections = self.db.get_all_sections()
        for sec in sections:
            if sec[1] == section:
                section_id = sec[0]
                break
        if not subject_id or not section_id:
            messagebox.showerror("Error", "Invalid subject or section.")
            return
        success, message = self.db.update_schedule(schedule_id, subject_id, section_id, day, start_time, end_time)
        if success:
            messagebox.showinfo("Success", message)
            window.destroy()
            for item in tree_view.get_children():
                tree_view.delete(item)
            schedules = self.db.get_all_schedules()
            for schedule in schedules:
                sch_id = schedule[0]
                subject_name = schedule[6]
                subject_code = schedule[7]
                section_name = schedule[8]
                day = schedule[3]
                start_time = schedule[4]
                end_time = schedule[5]
                tree_view.insert("", tk.END, values=(sch_id, f"{subject_code} - {subject_name}", section_name, day, start_time, end_time, "Edit | Delete"))
        else:
            messagebox.showerror("Error", message)

    def delete_schedule(self, schedule_id, tree_view):
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this schedule? This will only work if no students are enrolled."):
            success, message = self.db.delete_schedule(schedule_id)
            if success:
                messagebox.showinfo("Success", message)
                self.show_subjects_page()
            else:
                messagebox.showerror("Error", message)

    def show_reports_page(self):
        self.show_frame("reports")
        for widget in self.frames["reports"].winfo_children():
            widget.destroy()
        
        
        canvas = tk.Canvas(self.frames["reports"], bg="#f5f7fa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.frames["reports"], orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#f5f7fa")
        
        def on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", on_frame_configure)
             
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        
        header_frame = tk.Frame(scrollable_frame, bg="#f5f7fa", height=50)
        header_frame.pack(fill=tk.X, pady=20, padx=20)
        header_label = tk.Label(header_frame, text="Reports", font=("Segoe UI", 16, "bold"), bg="#f5f7fa")
        header_label.pack(side=tk.LEFT)
        
        selection_frame = tk.Frame(scrollable_frame, bg="#f5f7fa")
        selection_frame.pack(fill=tk.X, padx=20, pady=10)
        tk.Label(selection_frame, text="Select Report:", font=("Segoe UI", 11), bg="#f5f7fa").pack(side=tk.LEFT, padx=(0, 10))
        report_options = ["Enrollment Statistics", "Enrollees by Strand", "Enrollees by Status", "Subjects and Schedules"]
        report_var = tk.StringVar(value=report_options[0])
        report_dropdown = ttk.Combobox(selection_frame, textvariable=report_var, values=report_options, width=30)
        report_dropdown.pack(side=tk.LEFT)
        generate_button = tk.Button(selection_frame, text="Generate Report", font=("Segoe UI", 10), bg="#3498db", fg="white", command=lambda: self.generate_report(report_var.get(), report_frame))
        generate_button.pack(side=tk.LEFT, padx=10)
        export_button = tk.Button(selection_frame, text="Export to PDF", font=("Segoe UI", 10), bg="#27ae60", fg="white", command=lambda: self.export_report_to_pdf(report_var.get()))
        export_button.pack(side=tk.LEFT)
        
        report_frame = tk.Frame(scrollable_frame, bg="white")
        report_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.generate_report(report_options[0], report_frame)

    def generate_report(self, report_type, report_frame):
        for widget in report_frame.winfo_children():
            widget.destroy()
        header_label = tk.Label(report_frame, text=report_type, font=("Segoe UI", 14, "bold"), bg="white")
        header_label.pack(pady=10)
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        date_label = tk.Label(report_frame, text=f"Generated on: {current_date}", font=("Segoe UI", 10), bg="white")
        date_label.pack(pady=(0, 20))
        if report_type == "Enrollment Statistics":
            self.generate_enrollment_statistics_report(report_frame)
        elif report_type == "Enrollees by Strand":
            self.generate_enrollees_by_strand_report(report_frame)
        elif report_type == "Enrollees by Status":
            self.generate_enrollees_by_status_report(report_frame)
        elif report_type == "Subjects and Schedules":
            self.generate_subjects_schedules_report(report_frame)

    def generate_enrollment_statistics_report(self, report_frame):
        stats = self.db.get_enrollment_stats()
        stats_frame = tk.Frame(report_frame, bg="white")
        stats_frame.pack(fill=tk.X, pady=10)
        tk.Label(stats_frame, text="Total Enrollees:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=0, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(stats.get("total_enrollees", 0)), font=("Segoe UI", 12), bg="white").grid(row=0, column=1, sticky="w", padx=20, pady=5)
        pending = stats.get("by_status", {}).get("Pending", 0)
        confirmed = stats.get("by_status", {}).get("Confirmed", 0)
        rejected = stats.get("by_status", {}).get("Rejected", 0)
        tk.Label(stats_frame, text="Pending Enrollees:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=1, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(pending), font=("Segoe UI", 12), bg="white").grid(row=1, column=1, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text="Confirmed Enrollees:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=2, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(confirmed), font=("Segoe UI", 12), bg="white").grid(row=2, column=1, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text="Rejected Enrollees:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=3, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(rejected), font=("Segoe UI", 12), bg="white").grid(row=3, column=1, sticky="w", padx=20, pady=5)
        new_students = stats.get("by_type", {}).get("New", 0)
        old_students = stats.get("by_type", {}).get("Old", 0)
        tk.Label(stats_frame, text="New Students:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=4, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(new_students), font=("Segoe UI", 12), bg="white").grid(row=4, column=1, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text="Old Students:", font=("Segoe UI", 12, "bold"), bg="white").grid(row=5, column=0, sticky="w", padx=20, pady=5)
        tk.Label(stats_frame, text=str(old_students), font=("Segoe UI", 12), bg="white").grid(row=5, column=1, sticky="w", padx=20, pady=5)
        charts_frame = tk.Frame(report_frame, bg="white")
        charts_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        charts_frame.columnconfigure(0, weight=1)
        charts_frame.columnconfigure(1, weight=1)
        self.create_enrollment_charts(charts_frame, stats)

    def generate_enrollees_by_strand_report(self, report_frame):
        stats = self.db.get_enrollment_stats()
        strand_data = stats.get("by_strand", {})
        columns = ("Strand", "Number of Enrollees", "Percentage")
        tree = ttk.Treeview(report_frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        scrollbar = ttk.Scrollbar(report_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        total = stats.get("total_enrollees", 0)
        if total == 0:
            total = 1
        for strand, count in strand_data.items():
            percentage = (count / total) * 100
            tree.insert("", tk.END, values=(strand, count, f"{percentage:.1f}%"))
        chart_frame = tk.Frame(report_frame, bg="white", height=300)
        chart_frame.pack(fill=tk.X, pady=10)
        fig = plt.Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        labels = list(strand_data.keys())
        sizes = list(strand_data.values())
        if not sizes:
            labels = ['No Data']
            sizes = [1]
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.set_title('Enrollees by Strand')
        ax.axis('equal')
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def generate_enrollees_by_status_report(self, report_frame):
        stats = self.db.get_enrollment_stats()
        status_data = stats.get("by_status", {})
        columns = ("Status", "Number of Enrollees", "Percentage")
        tree = ttk.Treeview(report_frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        scrollbar = ttk.Scrollbar(report_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        total = stats.get("total_enrollees", 0)
        if total == 0:
            total = 1
        for status, count in status_data.items():
            percentage = (count / total) * 100
            tree.insert("", tk.END, values=(status, count, f"{percentage:.1f}%"))
        chart_frame = tk.Frame(report_frame, bg="white", height=300)
        chart_frame.pack(fill=tk.X, pady=10)
        fig = plt.Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        labels = list(status_data.keys())
        values = list(status_data.values())
        if not values:
            labels = ['No Data']
            values = [0]
        bars = ax.bar(labels, values, color=['#f39c12', '#2ecc71', '#e74c3c'])
        ax.set_title('Enrollees by Status')
        ax.set_ylabel('Number of Enrollees')
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height}', xy=(bar.get_x() + bar.get_width() / 2, height), xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def generate_subjects_schedules_report(self, report_frame):
        selection_frame = tk.Frame(report_frame, bg="white")
        selection_frame.pack(fill=tk.X, pady=10)
        tk.Label(selection_frame, text="Select Strand:", bg="white").pack(side=tk.LEFT, padx=(0, 10))
        strands = self.db.get_all_strands()
        strand_options = [strand[1] for strand in strands]
        strand_var = tk.StringVar()
        if strand_options:
            strand_var.set(strand_options[0])
        strand_dropdown = ttk.Combobox(selection_frame, textvariable=strand_var, values=strand_options, width=20)
        strand_dropdown.pack(side=tk.LEFT)
        tk.Label(selection_frame, text="Select Section:", bg="white").pack(side=tk.LEFT, padx=(20, 10))
        section_var = tk.StringVar()
        section_dropdown = ttk.Combobox(selection_frame, textvariable=section_var, width=20)
        section_dropdown.pack(side=tk.LEFT)
        def update_sections(*args):
            strand_id = None
            for strand in strands:
                if strand[1] == strand_var.get():
                    strand_id = strand[0]
                    break
            if strand_id:
                sections = self.db.get_sections_by_strand(strand_id)
                section_options = [sec[1] for sec in sections]
                section_dropdown['values'] = section_options
                if section_options:
                    section_dropdown.current(0)
                else:
                    section_var.set("")
            else:
                section_dropdown['values'] = []
                section_var.set("")
        strand_var.trace("w", update_sections)
        update_sections()
        show_button = tk.Button(selection_frame, text="Show Schedule", font=("Arial", 10), bg="#3498db", fg="white", command=lambda: self.show_schedule_report(strand_var.get(), section_var.get(), schedule_frame))
        show_button.pack(side=tk.LEFT, padx=10)
        schedule_frame = tk.Frame(report_frame, bg="white")
        schedule_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        tk.Label(schedule_frame, text="Select a strand and section to view the schedule.", font=("Arial", 12), bg="white").pack(pady=50)

    def show_schedule_report(self, strand, section, frame):
        for widget in frame.winfo_children():
            widget.destroy()
        strand_id = None
        section_id = None
        strands = self.db.get_all_strands()
        for s in strands:
            if s[1] == strand:
                strand_id = s[0]
                break
        if strand_id:
            sections = self.db.get_sections_by_strand(strand_id)
            for sec in sections:
                if sec[1] == section:
                    section_id = sec[0]
                    break
        if not strand_id or not section_id:
            tk.Label(frame, text="Strand or section not found.", font=("Arial", 12), bg="white").pack(pady=50)
            return
        schedules = self.db.get_schedules_by_section(section_id)
        if not schedules:
            tk.Label(frame, text=f"No schedules found for {section} ({strand}).", font=("Arial", 12), bg="white").pack(pady=50)
            return
        header_label = tk.Label(frame, text=f"Schedule for {section} ({strand})", font=("Arial", 12, "bold"), bg="white")
        header_label.pack(pady=10)
        columns = ("Subject Code", "Subject Name", "Day", "Start Time", "End Time")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        for schedule in schedules:
            tree.insert("", tk.END, values=(schedule[12], schedule[11], schedule[3], schedule[4], schedule[5]))

    def export_report_to_pdf(self, report_type):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf", 
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")], 
            title=f"Save {report_type} Report"
        )
        if not file_path:
            return
        
        try:
           
            doc = SimpleDocTemplate(file_path, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
            
            
            elements = []
            
            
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
            
            
            title = Paragraph(f"<b>{report_type}</b>", title_style)
            elements.append(title)
            
            
            date_text = f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            date_para = Paragraph(date_text, normal_style)
            elements.append(date_para)
            elements.append(Spacer(1, 20))
            
            
            school_header = Paragraph(
                "<b>SHS Enrollment System</b><br/>Senior High School Enrollment Report",
                ParagraphStyle('Center', parent=normal_style, alignment=TA_CENTER, fontSize=10)
            )
            elements.append(school_header)
            elements.append(Spacer(1, 30))
            
            if report_type == "Enrollment Statistics":
                stats = self.db.get_enrollment_stats()
                
                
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
                
                
                elements.append(Paragraph("Enrollees by Status", heading_style))
                elements.append(Spacer(1, 12))
                
                status_data = [['Status', 'Count', 'Percentage']]
                total = stats.get("total_enrollees", 0) or 1
                for status, count in stats.get("by_status", {}).items():
                    percentage = (count / total) * 100
                    status_data.append([status, str(count), f"{percentage:.1f}%"])
                
                status_table = Table(status_data, colWidths=[2*inch, 2*inch, 2*inch])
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
                
                
                elements.append(Paragraph("Enrollees by Strand", heading_style))
                elements.append(Spacer(1, 12))
                
                strand_data = [['Strand', 'Count', 'Percentage']]
                for strand, count in stats.get("by_strand", {}).items():
                    percentage = (count / total) * 100
                    strand_data.append([strand, str(count), f"{percentage:.1f}%"])
                
                strand_table = Table(strand_data, colWidths=[2*inch, 2*inch, 2*inch])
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
                stats = self.db.get_enrollment_stats()
                strand_data = stats.get("by_strand", {})
                total = stats.get("total_enrollees", 0) or 1
                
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
                
            elif report_type == "Enrollees by Status":
                stats = self.db.get_enrollment_stats()
                status_data = stats.get("by_status", {})
                total = stats.get("total_enrollees", 0) or 1
                
                elements.append(Paragraph("Status Distribution", heading_style))
                elements.append(Spacer(1, 12))
                
                table_data = [['Status', 'Number of Enrollees', 'Percentage']]
                for status, count in status_data.items():
                    percentage = (count / total) * 100
                    table_data.append([status, str(count), f"{percentage:.1f}%"])
                
                table = Table(table_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                elements.append(table)
                
            elif report_type == "Subjects and Schedules":
                elements.append(Paragraph("Subjects and Schedules Overview", heading_style))
                elements.append(Spacer(1, 12))
                
                note = Paragraph(
                    "This report shows all available schedules organized by strand and section. "
                    "For detailed schedule viewing, please use the interactive report viewer in the application.",
                    normal_style
                )
                elements.append(note)
                elements.append(Spacer(1, 20))
                
                
                schedules = self.db.get_all_schedules()
                
                if schedules:
                    table_data = [['Subject', 'Section', 'Day', 'Time']]
                    for schedule in schedules:
                        subject_code = schedule[7]
                        subject_name = schedule[6]
                        section_name = schedule[8]
                        day = schedule[3]
                        time = f"{schedule[4]} - {schedule[5]}"
                        table_data.append([f"{subject_code} - {subject_name}", section_name, day, time])
                    
                    table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1.5*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1abc9c')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                    ]))
                    elements.append(table)
            
            
            elements.append(Spacer(1, 30))
            footer_text = "This is a system-generated report from the SHS Enrollment System"
            footer = Paragraph(
                footer_text,
                ParagraphStyle('Footer', parent=normal_style, alignment=TA_CENTER, fontSize=8, textColor=colors.grey)
            )
            elements.append(footer)
            
            
            doc.build(elements)
            messagebox.showinfo("Export Successful", f"Report exported to {file_path}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
        
    def logout(self):
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            login_root = tk.Tk()
            from login import LoginWindow
            login_window = LoginWindow(login_root)
            login_root.mainloop()