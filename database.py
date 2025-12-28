import mysql.connector
import pymysql
pymysql.install_as_MySQLdb()
import os
from datetime import datetime
from mysql.connector import Error
from config import DB_CONFIG

class Database:
    def __init__(self):
        try:
            # Connect to existing database
            self.db = pymysql.connect(**DB_CONFIG)
            
            if not self.db.open:
                raise Error("Failed to connect to database")
                
            self.cursor = self.db.cursor()
            self.cursor.execute("USE shs_enrollment")
            
        except Error as e:
            if "Unknown database" in str(e):
                print("Database does not exist. Please create the database first.")
            print(f"Database connection failed: {e}")
            raise
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        try:
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS strands (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(50) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                description TEXT
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(50) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                strand_id INT,
                description TEXT,
                units INT DEFAULT 3,
                FOREIGN KEY (strand_id) REFERENCES strands(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sections (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                strand_id INT,
                max_students INT DEFAULT 40,
                FOREIGN KEY (strand_id) REFERENCES strands(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS schedules (
                id INT AUTO_INCREMENT PRIMARY KEY,
                subject_id INT,
                section_id INT,
                day VARCHAR(50) NOT NULL,
                start_time VARCHAR(50) NOT NULL,
                end_time VARCHAR(50) NOT NULL,
                FOREIGN KEY (subject_id) REFERENCES subjects(id),
                FOREIGN KEY (section_id) REFERENCES sections(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_details (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNIQUE,
                student_type VARCHAR(50) NOT NULL,
                lrn VARCHAR(50) UNIQUE,
                strand_id INT,
                section_id INT,
                status VARCHAR(50) DEFAULT 'Pending',
                requirements_complete BOOLEAN DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (strand_id) REFERENCES strands(id),
                FOREIGN KEY (section_id) REFERENCES sections(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                academic_year VARCHAR(50) NOT NULL,
                semester VARCHAR(50) NOT NULL,
                date_enrolled TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(50) DEFAULT 'Pending',
                FOREIGN KEY (student_id) REFERENCES student_details(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollment_subjects (
                id INT AUTO_INCREMENT PRIMARY KEY,
                enrollment_id INT,
                subject_id INT,
                schedule_id INT,
                FOREIGN KEY (enrollment_id) REFERENCES enrollments(id),
                FOREIGN KEY (subject_id) REFERENCES subjects(id),
                FOREIGN KEY (schedule_id) REFERENCES schedules(id)
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS requirements (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) UNIQUE NOT NULL,
                description TEXT,
                required_for VARCHAR(50) NOT NULL
            )
            ''')
            
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_requirements (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                requirement_id INT,
                is_submitted BOOLEAN DEFAULT 0,
                date_submitted TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES student_details(id),
                FOREIGN KEY (requirement_id) REFERENCES requirements(id)
            )
            ''')
            
            self.commit()
            self.initialize_default_data()
            self.commit()
        except Error as e:
            print(f"Error creating tables: {e}")
            raise

    def close(self):
        """Close the database connection"""
        if self.db:
            self.db.close()
            print("Database connection closed")
    
    def commit(self):
        """Commit changes to the database"""
        if self.db:
            self.db.commit()
    
    def initialize_default_data(self):
        """Initialize default data for the application"""
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute(
                "INSERT INTO users (username, password, role, name, email) VALUES (%s, %s, %s, %s, %s)",
                ("admin", "admin123", "admin", "Administrator", "admin@school.edu")
            )
        
        strands = [
            ("ABM", "Accountancy, Business and Management", "Focused on business-related subjects"),
            ("STEM", "Science, Technology, Engineering, and Mathematics", "Focused on science and mathematics"),
            ("HUMSS", "Humanities and Social Sciences", "Focused on social sciences and humanities"),
            ("GAS", "General Academic Strand", "General academic studies")
        ]
        
        for strand in strands:
            self.cursor.execute("SELECT COUNT(*) FROM strands WHERE code=%s", (strand[0],))
            if self.cursor.fetchone()[0] == 0:
                self.cursor.execute("INSERT INTO strands (code, name, description) VALUES (%s, %s, %s)", strand)
        
        requirements = [
            ("Form 138", "Report Card", "Both"),
            ("Birth Certificate", "PSA/NSO Birth Certificate", "Both"),
            ("Good Moral Certificate", "Certificate of Good Moral Character", "Both"),
            ("Form 137", "Permanent Record", "New"),
            ("Medical Certificate", "Health Certificate", "Both")
        ]
        
        for req in requirements:
            self.cursor.execute("SELECT COUNT(*) FROM requirements WHERE name=%s", (req[0],))
            if self.cursor.fetchone()[0] == 0:
                self.cursor.execute("INSERT INTO requirements (name, description, required_for) VALUES (%s, %s, %s)", req)
        
        self.commit()
    
    def add_user(self, username, password, role, name, email=None):
        """Add a new user to the database"""
        try:
            self.cursor.execute(
                "INSERT INTO users (username, password, role, name, email) VALUES (%s, %s, %s, %s, %s)",
                (username, password, role, name, email)
            )
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"User {username} already exists")
            return False
    
    def get_user(self, username, password):
        """Get user by username and password"""
        self.cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s", 
            (username, password)
        )
        return self.cursor.fetchone()
    
    def get_all_users_by_role(self, role):
        """Get all users by role"""
        self.cursor.execute("SELECT * FROM users WHERE role=%s", (role,))
        return self.cursor.fetchall()
    
    def add_student_details(self, user_id, student_type, lrn, strand_id, section_id):
        """Add student details with proper strand handling"""
        try:
            # Verify strand exists
            if strand_id:
                self.cursor.execute("SELECT id FROM strands WHERE id = %s", (strand_id,))
                if not self.cursor.fetchone():
                    raise Exception("Invalid strand ID")

            # Handle empty LRN - convert empty string to None
            lrn_value = lrn if lrn and lrn.strip() else None

            # Insert student details with null LRN if empty
            self.cursor.execute("""
                INSERT INTO student_details 
                (user_id, student_type, lrn, strand_id, section_id, status)
                VALUES (%s, %s, %s, %s, %s, 'Pending')
            """, (user_id, student_type, lrn_value, strand_id, section_id))
            
            # Get the student_id
            student_id = self.cursor.lastrowid
            
            # Basic requirements setup...
            basic_requirements = [
                ("Down Payment", "Initial payment for enrollment", True),
                ("Form 138", "Previous school card/grades", True),
                ("Birth Certificate", "NSO/PSA Birth Certificate", True),
                ("Good Moral Certificate", "Certificate of good moral character", False)
            ]
            
            for name, desc, auto_submit in basic_requirements:
                # Check if requirement exists
                self.cursor.execute("SELECT id FROM requirements WHERE name = %s", (name,))
                result = self.cursor.fetchone()
                
                if result:
                    req_id = result[0]
                else:
                    # Add new requirement
                    self.cursor.execute("""
                        INSERT INTO requirements (name, description, required_for)
                        VALUES (%s, %s, %s)
                    """, (name, desc, student_type))
                    req_id = self.cursor.lastrowid
                
                # Auto-submit if specified
                if auto_submit:
                    self.cursor.execute("""
                        INSERT INTO student_requirements 
                        (student_id, requirement_id, is_submitted, date_submitted)
                        VALUES (%s, %s, 1, CURRENT_TIMESTAMP)
                    """, (student_id, req_id))
            
            self.db.commit()
            return True
        except Exception as e:
            print(f"Error adding student details: {e}")
            self.db.rollback()
            return False
    
    def update_student_status(self, student_id, status):
        """Update student status and assign subjects if confirmed"""
        try:
            # Update status
            self.cursor.execute("""
                UPDATE student_details 
                SET status = %s 
                WHERE id = %s
            """, (status, student_id))

            # If confirmed, assign subjects
            if status == 'Confirmed':
                self.cursor.execute("""
                    SELECT strand_id FROM student_details WHERE id = %s
                """, (student_id,))
                result = self.cursor.fetchone()
                if result and result[0]:
                    self.assign_subjects_to_student(student_id, result[0])

            self.db.commit()
            return True
        except Exception as e:
            print(f"Error updating status: {e}")
            self.db.rollback()
            return False

    def get_all_enrollees(self, status=None):
        """Get all enrollees with optional status filter"""
        if (status):
            self.cursor.execute("""
                SELECT sd.*, u.name, u.username, s.code AS strand_code, sec.name AS section_name
                FROM student_details sd
                JOIN users u ON sd.user_id = u.id
                LEFT JOIN strands s ON sd.strand_id = s.id
                LEFT JOIN sections sec ON sd.section_id = sec.id
                WHERE sd.status=%s
            """, (status,))
        else:
            self.cursor.execute("""
                SELECT sd.*, u.name, u.username, s.code AS strand_code, sec.name AS section_name
                FROM student_details sd
                JOIN users u ON sd.user_id = u.id
                LEFT JOIN strands s ON sd.strand_id = s.id
                LEFT JOIN sections sec ON sd.section_id = sec.id
            """)
        return self.cursor.fetchall()
    
    def get_all_strands(self):
        """Get all available strands"""
        try:
            self.cursor.execute("SELECT * FROM strands ORDER BY code")
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error getting strands: {e}")
            return []
    
    def get_strand_by_id(self, strand_id):
        """Get strand details by ID"""
        try:
            self.cursor.execute("SELECT * FROM strands WHERE id = %s", (strand_id,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting strand: {e}")
            return None
    
    def add_subject(self, code, name, strand_id=None, description=None, units=3):
        """Add a new subject"""
        try:
            self.cursor.execute(
                "INSERT INTO subjects (code, name, strand_id, description, units) VALUES (%s, %s, %s, %s, %s)",
                (code, name, strand_id, description, units)
            )
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Subject {code} already exists")
            return False
    
    def get_subjects_by_strand(self, strand_id):
        """Get all subjects for a specific strand"""
        self.cursor.execute("SELECT * FROM subjects WHERE strand_id=%s OR strand_id IS NULL", (strand_id,))
        return self.cursor.fetchall()
    
    def add_section(self, name, strand_id, max_students=40):
        """Add a new section"""
        try:
            self.cursor.execute(
                "INSERT INTO sections (name, strand_id, max_students) VALUES (%s, %s, %s)",
                (name, strand_id, max_students)
            )
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Error adding section {name}")
            return False
    
    def get_sections_by_strand(self, strand_id):
        """Get all sections for a specific strand"""
        self.cursor.execute("SELECT * FROM sections WHERE strand_id=%s", (strand_id,))
        return self.cursor.fetchall()
    
    def add_schedule(self, subject_id, section_id, day, start_time, end_time):
        """Add a new schedule"""
        try:
            # Verify if there's a conflict
            self.cursor.execute("""
                SELECT COUNT(*) FROM schedules 
                WHERE section_id = %s AND day = %s AND (
                    (start_time <= %s AND end_time > %s) OR
                    (start_time < %s AND end_time >= %s) OR
                    (start_time >= %s AND end_time <= %s)
                )
            """, (section_id, day, start_time, start_time, end_time, end_time, start_time, end_time))
            
            if self.cursor.fetchone()[0] > 0:
                return False, "Time slot conflicts with existing schedule"

            self.cursor.execute("""
                INSERT INTO schedules (subject_id, section_id, day, start_time, end_time)
                VALUES (%s, %s, %s, %s, %s)
            """, (subject_id, section_id, day, start_time, end_time))
            self.commit()
            return True, "Schedule added successfully"
        except pymysql.Error as e:
            print(f"Error adding schedule: {e}")
            return False, str(e)

    def update_schedule(self, schedule_id, subject_id, section_id, day, start_time, end_time):
        """Update an existing schedule"""
        try:
            # Verify if there's a conflict (excluding current schedule)
            self.cursor.execute("""
                SELECT COUNT(*) FROM schedules 
                WHERE section_id = %s AND day = %s AND id != %s AND (
                    (start_time <= %s AND end_time > %s) OR
                    (start_time < %s AND end_time >= %s) OR
                    (start_time >= %s AND end_time <= %s)
                )
            """, (section_id, day, schedule_id, start_time, start_time, end_time, end_time, start_time, end_time))
            
            if self.cursor.fetchone()[0] > 0:
                return False, "Time slot conflicts with existing schedule"

            self.cursor.execute("""
                UPDATE schedules 
                SET subject_id = %s, section_id = %s, day = %s, start_time = %s, end_time = %s
                WHERE id = %s
            """, (subject_id, section_id, day, start_time, end_time, schedule_id))
            self.commit()
            return True, "Schedule updated successfully"
        except pymysql.Error as e:
            print(f"Error updating schedule: {e}")
            return False, str(e)

    def delete_schedule(self, schedule_id):
        """Delete a schedule"""
        try:
            # Check if schedule is being used in enrollment_subjects
            self.cursor.execute("SELECT COUNT(*) FROM enrollment_subjects WHERE schedule_id = %s", (schedule_id,))
            if self.cursor.fetchone()[0] > 0:
                return False, "Cannot delete schedule that is assigned to students"
            
            self.cursor.execute("DELETE FROM schedules WHERE id = %s", (schedule_id,))
            self.commit()
            return True, "Schedule deleted successfully"
        except pymysql.Error as e:
            print(f"Error deleting schedule: {e}")
            return False, str(e)

    def get_schedule_by_id(self, schedule_id):
        """Get schedule details by ID"""
        try:
            self.cursor.execute("""
                SELECT s.*, sub.name as subject_name, sub.code as subject_code,
                       sec.name as section_name
                FROM schedules s
                JOIN subjects sub ON s.subject_id = sub.id
                JOIN sections sec ON s.section_id = sec.id
                WHERE s.id = %s
            """, (schedule_id,))
            return self.cursor.fetchone()
        except pymysql.Error as e:
            print(f"Error getting schedule: {e}")
            return None

    def get_all_schedules(self, section_id=None):
        """Get all schedules with optional section filter"""
        try:
            if section_id:
                self.cursor.execute("""
                    SELECT s.id, s.subject_id, s.section_id, s.day, s.start_time, s.end_time,
                           sub.name as subject_name, sub.code as subject_code,
                           sec.name as section_name
                    FROM schedules s
                    JOIN subjects sub ON s.subject_id = sub.id
                    JOIN sections sec ON s.section_id = sec.id
                    WHERE s.section_id = %s
                    ORDER BY s.day, s.start_time
                """, (section_id,))
            else:
                self.cursor.execute("""
                    SELECT s.id, s.subject_id, s.section_id, s.day, s.start_time, s.end_time,
                           sub.name as subject_name, sub.code as subject_code,
                           sec.name as section_name
                    FROM schedules s
                    JOIN subjects sub ON s.subject_id = sub.id
                    JOIN sections sec ON s.section_id = sec.id
                    ORDER BY s.day, s.start_time
                """)
            return self.cursor.fetchall()
        except pymysql.Error as e:
            print(f"Error getting schedules: {e}")
            return []

    def get_schedules_by_section(self, section_id):
        """Get all schedules for a specific section"""
        try:
            self.cursor.execute("""
                SELECT s.id, s.subject_id, s.section_id, s.day, s.start_time, s.end_time,
                       sub.name AS subject_name, sub.code AS subject_code,
                       sec.name AS section_name
                FROM schedules s
                JOIN subjects sub ON s.subject_id = sub.id
                JOIN sections sec ON s.section_id = sec.id
                WHERE s.section_id = %s
                ORDER BY s.day, s.start_time
            """, (section_id,))
            return self.cursor.fetchall()
        except pymysql.Error as e:
            print(f"Error getting schedules: {e}")
            return []

    def create_enrollment(self, student_id, academic_year, semester):
        """Create a new enrollment record"""
        try:
            self.cursor.execute(
                "INSERT INTO enrollments (student_id, academic_year, semester) VALUES (%s, %s, %s)",
                (student_id, academic_year, semester)
            )
            self.commit()
            return self.cursor.lastrowid
        except pymysql.Error as e:
            print(f"Error creating enrollment: {e}")
            return None
    
    def add_enrollment_subject(self, enrollment_id, subject_id, schedule_id):
        """Add a subject to enrollment"""
        try:
            self.cursor.execute(
                "INSERT INTO enrollment_subjects (enrollment_id, subject_id, schedule_id) VALUES (%s, %s, %s)",
                (enrollment_id, subject_id, schedule_id)
            )
            self.commit()
            return True
        except pymysql.Error as e:
            print(f"Error adding enrollment subject: {e}")
            return False
    
    def get_student_enrollment(self, student_id):
        """Get student enrollment details"""
        try:
            self.cursor.execute("""
                SELECT * FROM enrollments 
                WHERE student_id = %s 
                ORDER BY id DESC LIMIT 1
            """, (student_id,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting enrollment: {e}")
            return None
    
    def get_enrollment_subjects(self, enrollment_id):
        """Get all subjects for an enrollment"""
        try:
            self.cursor.execute("""
                SELECT 
                    es.id,
                    es.enrollment_id,
                    es.subject_id,
                    es.schedule_id,
                    s.code AS subject_code,
                    s.name AS subject_name,
                    s.units,
                    s.description AS subject_description,
                    sch.day,
                    sch.start_time,
                    sch.end_time,
                    sec.name AS section_name,
                    sec.id AS section_id
                FROM enrollment_subjects es
                JOIN subjects s ON es.subject_id = s.id
                JOIN schedules sch ON es.schedule_id = sch.id
                JOIN sections sec ON sch.section_id = sec.id
                WHERE es.enrollment_id = %s
                ORDER BY sch.day, sch.start_time
            """, (enrollment_id,))
            return self.cursor.fetchall()
        except pymysql.Error as e:
            print(f"Error getting enrollment subjects: {e}")
            return []
    
    def get_all_requirements(self, student_type="Both"):
        """Get all requirements based on student type"""
        self.cursor.execute("""
            SELECT * FROM requirements 
            WHERE required_for=%s OR required_for='Both'
        """, (student_type,))
        return self.cursor.fetchall()
    
    def update_student_requirement(self, student_id, requirement_id, is_submitted):
        """Update a student requirement submission status"""
        try:
            # Check if record exists
            self.cursor.execute("""
                SELECT * FROM student_requirements 
                WHERE student_id=%s AND requirement_id=%s
            """, (student_id, requirement_id))
            
            exists = self.cursor.fetchone()
            
            if exists:
                self.cursor.execute("""
                    UPDATE student_requirements 
                    SET is_submitted=%s, date_submitted=CURRENT_TIMESTAMP
                    WHERE student_id=%s AND requirement_id=%s
                """, (is_submitted, student_id, requirement_id))
            else:
                self.cursor.execute("""
                    INSERT INTO student_requirements 
                    (student_id, requirement_id, is_submitted, date_submitted)
                    VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
                """, (student_id, requirement_id, is_submitted))
            
            self.db.commit()
            
            # Update requirements completion status
            self.update_requirements_status(student_id)
            return True
            
        except Error as e:
            print(f"Error updating requirement: {e}")
            self.db.rollback()
            return False

    def update_requirements_status(self, student_id):
        """Update the requirements_complete status in student_details"""
        try:
            # Count total and submitted requirements
            self.cursor.execute("""
                SELECT COUNT(*) as total,
                       SUM(CASE WHEN sr.is_submitted THEN 1 ELSE 0 END) as submitted
                FROM requirements r
                LEFT JOIN student_requirements sr 
                    ON r.id = sr.requirement_id 
                    AND sr.student_id = %s
            """, (student_id,))
            
            result = self.cursor.fetchone()
            if result:
                total, submitted = result
                is_complete = total > 0 and total == submitted
                
                # Update student_details
                self.cursor.execute("""
                    UPDATE student_details
                    SET requirements_complete = %s
                    WHERE id = %s
                """, (is_complete, student_id))
                
                self.db.commit() 
        except Exception as e:
            print(f"Error updating requirements status: {str(e)}")

    def get_student_requirements(self, student_id):
        """Get all requirements and their submission status for a student"""
        try:
            self.cursor.execute("""
                SELECT r.id, r.name, r.description, r.required_for,
                       COALESCE(sr.is_submitted, 0) as is_submitted,
                       sr.date_submitted
                FROM requirements r
                LEFT JOIN student_requirements sr ON r.id = sr.requirement_id 
                    AND sr.student_id = %s
                ORDER BY r.id
            """, (student_id,))
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error fetching requirements: {e}")
            return []
    
    def get_enrollment_stats(self):
        """Get enrollment statistics"""
        stats = {}
        
        self.cursor.execute("SELECT COUNT(*) FROM student_details")
        stats["total_enrollees"] = self.cursor.fetchone()[0]
        
        self.cursor.execute("""
            SELECT status, COUNT(*) FROM student_details
            GROUP BY status
        """)
        stats["by_status"] = dict(self.cursor.fetchall())
        
        self.cursor.execute("""
            SELECT s.code, COUNT(*)
            FROM student_details sd
            JOIN strands s ON sd.strand_id = s.id
            GROUP BY s.code
        """)
        stats["by_strand"] = dict(self.cursor.fetchall())
        
        self.cursor.execute("""
            SELECT student_type, COUNT(*)
            FROM student_details
            GROUP BY student_type
        """)
        stats["by_type"] = dict(self.cursor.fetchall())
        
        return stats

    def update_enrollee(self, student_id, user_id, name, student_type, lrn, strand_id, section_id, status, requirements_complete):
        """Update enrollee information with proper strand handling"""
        try:
            # Begin transaction
            self.cursor.execute("START TRANSACTION")
            
            # Update user details
            self.cursor.execute("""
                UPDATE users 
                SET name = %s
                WHERE id = %s
            """, (name, user_id))

            # Get current strand_id
            self.cursor.execute("SELECT strand_id FROM student_details WHERE id = %s", (student_id,))
            current_strand = self.cursor.fetchone()
            
            # Handle empty LRN - convert empty string to None
            lrn_value = lrn if lrn and lrn.strip() else None
            
            # Update student details
            self.cursor.execute("""
                UPDATE student_details 
                SET student_type = %s,
                    lrn = %s,
                    strand_id = %s,
                    section_id = %s,
                    status = %s,
                    requirements_complete = %s
                WHERE id = %s
            """, (student_type, lrn_value, strand_id, section_id, status, requirements_complete, student_id))

            # If strand changed, handle subject/schedule updates as before
            if current_strand and current_strand[0] != strand_id:
                # Clear existing enrollment subjects
                self.cursor.execute("""
                    DELETE es FROM enrollment_subjects es
                    INNER JOIN enrollments e ON es.enrollment_id = e.id
                    WHERE e.student_id = %s
                """, (student_id,))
                
                # Assign new subjects if confirmed
                if status == 'Confirmed' and strand_id:
                    self.assign_subjects_to_student(student_id, strand_id)

            self.db.commit()
            return True
            
        except Exception as e:
            print(f"Error updating enrollee: {e}")
            self.db.rollback()
            return False

    def assign_subjects_to_student(self, student_id, strand_id):
        """Assign default subjects to a student based on their strand"""
        try:
            # Get enrollment ID or create new enrollment
            self.cursor.execute("""
                INSERT INTO enrollments (student_id, academic_year, semester, date_enrolled, status)
                VALUES (%s, '2024-2025', 'First', CURRENT_TIMESTAMP, 'Pending')
            """, (student_id,))
            enrollment_id = self.cursor.lastrowid

            # Get default subjects for the strand
            self.cursor.execute("""
                SELECT s.id, s.code, s.name 
                FROM subjects s
                WHERE s.strand_id = %s OR s.strand_id IS NULL
            """, (strand_id,))
            subjects = self.cursor.fetchall()

            # Default schedule times
            schedule_times = [
                ('Monday', '08:00', '09:30'),
                ('Monday', '09:30', '11:00'),
                ('Tuesday', '08:00', '09:30'),
                ('Tuesday', '09:30', '11:00'),
                ('Wednesday', '08:00', '09:30'),
                ('Wednesday', '09:30', '11:00'),
            ]

            # Assign subjects with schedules
            for subject, schedule in zip(subjects, schedule_times):
                subject_id = subject[0]
                day, start, end = schedule
                
                # Create schedule using correct column name (day)
                self.cursor.execute("""
                    INSERT INTO schedules (subject_id, section_id, day, start_time, end_time)
                    VALUES (%s, NULL, %s, %s, %s)
                """, (subject_id, day, start, end))
                schedule_id = self.cursor.lastrowid
                
                # Link subject and schedule to enrollment
                self.cursor.execute("""
                    INSERT INTO enrollment_subjects (enrollment_id, subject_id, schedule_id)
                    VALUES (%s, %s, %s)
                """, (enrollment_id, subject_id, schedule_id))

            self.db.commit()
            return True
        except Exception as e:
            print(f"Error assigning subjects: {e}")
            self.db.rollback()
            return False

    def get_schedule_by_details(self, subject_code, day, start_time, end_time):
        """Get schedule by its details"""
        try:
            self.cursor.execute("""
                SELECT sch.*, s.id as subject_id 
                FROM schedules sch
                JOIN subjects s ON sch.subject_id = s.id
                WHERE s.code = %s AND sch.day = %s 
                AND sch.start_time = %s AND sch.end_time = %s
            """, (subject_code, day, start_time, end_time))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting schedule: {e}")
            return None

    def update_enrollment_subjects(self, enrollment_id, schedules):
        """Update enrollment subjects with new schedule assignments"""
        try:
            # Begin transaction
            self.cursor.execute("START TRANSACTION")
            
            # Remove existing subject enrollments
            self.cursor.execute("""
                DELETE FROM enrollment_subjects 
                WHERE enrollment_id = %s
            """, (enrollment_id,))
            
            # Add new subject enrollments
            for schedule in schedules:
                self.cursor.execute("""
                    INSERT INTO enrollment_subjects 
                    (enrollment_id, subject_id, schedule_id)
                    VALUES (%s, %s, %s)
                """, (enrollment_id, schedule[1], schedule[0]))
            
            self.db.commit()
            return True
        except Exception as e:
            print(f"Error updating enrollment subjects: {e}")
            self.db.rollback()
            return False

    def add_strand(self, code, name, description=None):
        """Add a new strand"""
        try:
            self.cursor.execute("""
                INSERT INTO strands (code, name, description)
                VALUES (%s, %s, %s)
            """, (code, name, description))
            self.commit()
            return True
        except mysql.connector.IntegrityError as e:
            print(f"Error adding strand: {e}")
            return False

    def update_strand(self, strand_id, code, name, description=None):
        """Update an existing strand"""
        try:
            self.cursor.execute("""
                UPDATE strands
                SET code = %s, name = %s, description = %s
                WHERE id = %s
            """, (code, name, description, strand_id))
            self.commit()
            return True
        except mysql.connector.IntegrityError as e:
            print(f"Error updating strand: {e}")
            return False

    def delete_strand(self, strand_id):
        """Delete a strand if it has no dependencies"""
        try:
            # Check for dependencies
            self.cursor.execute("SELECT COUNT(*) FROM subjects WHERE strand_id = %s", (strand_id,))
            subject_count = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(*) FROM sections WHERE strand_id = %s", (strand_id,))
            section_count = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(*) FROM student_details WHERE strand_id = %s", (strand_id,))
            student_count = self.cursor.fetchone()[0]
            
            if subject_count > 0 or section_count > 0 or student_count > 0:
                return False, "Cannot delete strand with existing subjects, sections, or students"
            
            # Delete the strand if no dependencies
            self.cursor.execute("DELETE FROM strands WHERE id = %s", (strand_id,))
            self.commit()
            return True, "Strand deleted successfully"
        except Exception as e:
            print(f"Error deleting strand: {e}")
            return False, str(e)

    def add_subject(self, code, name, strand_id=None, description=None, units=3):
        """Add a new subject"""
        try:
            self.cursor.execute("""
                INSERT INTO subjects (code, name, strand_id, description, units)
                VALUES (%s, %s, %s, %s, %s)
            """, (code, name, strand_id, description, units))
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Subject {code} already exists")
            return False

    def update_subject(self, subject_id, code, name, strand_id=None, description=None, units=3):
        """Update an existing subject"""
        try:
            self.cursor.execute("""
                UPDATE subjects
                SET code = %s, name = %s, strand_id = %s, description = %s, units = %s
                WHERE id = %s
            """, (code, name, strand_id, description, units, subject_id))
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Error updating subject {code}")
            return False

    def delete_subject(self, subject_id):
        """Delete a subject"""
        try:
            # Check if subject is being used in schedules
            self.cursor.execute("SELECT COUNT(*) FROM schedules WHERE subject_id = %s", (subject_id,))
            if self.cursor.fetchone()[0] > 0:
                return False, "Cannot delete subject that has existing schedules"
            
            # Delete the subject
            self.cursor.execute("DELETE FROM subjects WHERE id = %s", (subject_id,))
            self.commit()
            return True, "Subject deleted successfully"
        except Exception as e:
            return False, str(e)

    def get_all_subjects(self, strand_id=None):
        """Get all subjects with optional strand filter"""
        try:
            if strand_id:
                self.cursor.execute("""
                    SELECT s.*, str.code as strand_code
                    FROM subjects s
                    LEFT JOIN strands str ON s.strand_id = str.id
                    WHERE s.strand_id = %s OR s.strand_id IS NULL
                    ORDER BY s.code
                """, (strand_id,))
            else:
                self.cursor.execute("""
                    SELECT s.*, str.code as strand_code
                    FROM subjects s
                    LEFT JOIN strands str ON s.strand_id = str.id
                    ORDER BY s.code
                """)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error getting subjects: {e}")
            return []

    def get_subject_by_id(self, subject_id):
        """Get subject details by ID"""
        try:
            self.cursor.execute("""
                SELECT s.*, str.code as strand_code
                FROM subjects s
                LEFT JOIN strands str ON s.strand_id = str.id
                WHERE s.id = %s
            """, (subject_id,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting subject: {e}")
            return None

    def add_section(self, name, strand_id, max_students=40):
        """Add a new section"""
        try:
            self.cursor.execute("""
                INSERT INTO sections (name, strand_id, max_students)
                VALUES (%s, %s, %s)
            """, (name, strand_id, max_students))
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Error adding section {name}")
            return False

    def update_section(self, section_id, name, strand_id, max_students=40):
        """Update an existing section"""
        try:
            self.cursor.execute("""
                UPDATE sections
                SET name = %s, strand_id = %s, max_students = %s
                WHERE id = %s
            """, (name, strand_id, max_students, section_id))
            self.commit()
            return True
        except pymysql.IntegrityError:
            print(f"Error updating section {name}")
            return False

    def delete_section(self, section_id):
        """Delete a section"""
        try:
            # Check if section is being used by students or schedules
            self.cursor.execute("""
                SELECT COUNT(*) FROM student_details WHERE section_id = %s
                UNION ALL
                SELECT COUNT(*) FROM schedules WHERE section_id = %s
            """, (section_id, section_id))
            
            results = self.cursor.fetchall()
            if results[0][0] > 0 or results[1][0] > 0:
                return False, "Cannot delete section that has existing students or schedules"
            
            # Delete the section
            self.cursor.execute("DELETE FROM sections WHERE id = %s", (section_id,))
            self.commit()
            return True, "Section deleted successfully"
        except Exception as e:
            return False, str(e)

    def get_all_sections(self, strand_id=None):
        """Get all sections with optional strand filter"""
        try:
            if strand_id:
                self.cursor.execute("""
                    SELECT s.*, str.name as strand_name, str.code as strand_code
                    FROM sections s
                    LEFT JOIN strands str ON s.strand_id = str.id
                    WHERE s.strand_id = %s
                """, (strand_id,))
            else:
                self.cursor.execute("""
                    SELECT s.*, str.name as strand_name, str.code as strand_code
                    FROM sections s
                    LEFT JOIN strands str ON s.strand_id = str.id
                """)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error getting sections: {e}")
            return []

    def get_section_by_id(self, section_id):
        """Get section details by ID"""
        try:
            self.cursor.execute("""
                SELECT s.*, str.name as strand_name, str.code as strand_code
                FROM sections s
                LEFT JOIN strands str ON s.strand_id = str.id
                WHERE s.id = %s
            """, (section_id,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting section: {e}")
            return None

    def get_available_schedules_for_student(self, student_id, section_id=None):
        """Get available schedules based on student's strand"""
        try:
            # Get student's strand first
            self.cursor.execute("""
                SELECT strand_id FROM student_details WHERE id = %s
            """, (student_id,))
            result = self.cursor.fetchone()
            if not result:
                return []
            
            strand_id = result[0]
            
            # Get schedules for the student's strand
            if section_id:
                self.cursor.execute("""
                    SELECT DISTINCT s.id, s.subject_id, s.section_id, s.day, 
                           s.start_time, s.end_time, sub.name as subject_name, 
                           sub.code as subject_code, sec.name as section_name
                    FROM schedules s
                    JOIN subjects sub ON s.subject_id = sub.id
                    JOIN sections sec ON s.section_id = sec.id
                    WHERE (sub.strand_id = %s OR sub.strand_id IS NULL)
                    AND sec.id = %s
                    ORDER BY s.day, s.start_time
                """, (strand_id, section_id))
            else:
                self.cursor.execute("""
                    SELECT DISTINCT s.id, s.subject_id, s.section_id, s.day, 
                           s.start_time, s.end_time, sub.name as subject_name, 
                           sub.code as subject_code, sec.name as section_name
                    FROM schedules s
                    JOIN subjects sub ON s.subject_id = sub.id
                    JOIN sections sec ON s.section_id = sec.id
                    WHERE (sub.strand_id = %s OR sub.strand_id IS NULL)
                    AND sec.strand_id = %s
                    ORDER BY s.day, s.start_time
                """, (strand_id, strand_id))
            
            return self.cursor.fetchall()
        except pymysql.Error as e:
            print(f"Error getting available schedules: {e}")
            return []

    def update_enrollment_subjects(self, enrollment_id, schedules):
        """Update enrollment subjects with new schedule assignments"""
        try:
            # Begin transaction
            self.cursor.execute("START TRANSACTION")
            
            # Remove existing subject enrollments
            self.cursor.execute("""
                DELETE FROM enrollment_subjects 
                WHERE enrollment_id = %s
            """, (enrollment_id,))
            
            # Add new subject enrollments
            for schedule in schedules:
                self.cursor.execute("""
                    INSERT INTO enrollment_subjects 
                    (enrollment_id, subject_id, schedule_id)
                    VALUES (%s, %s, %s)
                """, (enrollment_id, schedule[1], schedule[0]))
            
            self.db.commit()
            return True
        except Exception as e:
            print(f"Error updating enrollment subjects: {e}")
            self.db.rollback()
            return False

    def check_schedule_conflict(self, schedule_id, student_id):
        """Check if a schedule conflicts with student's existing schedules"""
        try:
            self.cursor.execute("""
                SELECT s2.day, s2.start_time, s2.end_time
                FROM enrollment_subjects es1
                JOIN schedules s1 ON es1.schedule_id = %s
                JOIN enrollment_subjects es2 ON es2.enrollment_id = es1.enrollment_id
                JOIN schedules s2 ON es2.schedule_id = s2.id
                WHERE es1.enrollment_id IN (
                    SELECT id FROM enrollments WHERE student_id = %s
                )
                AND s1.day = s2.day
                AND (
                    (s1.start_time BETWEEN s2.start_time AND s2.end_time)
                    OR (s1.end_time BETWEEN s2.start_time AND s2.end_time)
                )
            """, (schedule_id, student_id))
            
            conflicts = self.cursor.fetchall()
            return len(conflicts) > 0
        except pymysql.Error as e:
            print(f"Error checking schedule conflict: {e}")
            return False
        # ----------------------------------------------------------------
# Temporary code for setup/initialization (Add this at the bottom)
# ----------------------------------------------------------------
# Add these methods to your Database class in database.py
# Place them after your existing methods (around line 600)

def count_students_in_section(self, section_id):
    """
    Count the number of students currently assigned to a section.
    Only counts confirmed students.
    """
    try:
        self.cursor.execute("""
            SELECT COUNT(*) 
            FROM student_details 
            WHERE section_id = %s AND status = 'Confirmed'
        """, (section_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        print(f"Error counting students in section: {e}")
        return 0

def get_schedule_by_details(self, subject_code, day, start_time, end_time):
    """
    Get a schedule by its details (subject code, day, time).
    Returns schedule with all necessary information.
    """
    try:
        self.cursor.execute("""
            SELECT s.id, s.subject_id, s.section_id, s.day, s.start_time, s.end_time,
                   sub.name as subject_name, sub.code as subject_code,
                   sec.name as section_name
            FROM schedules s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN sections sec ON s.section_id = sec.id
            WHERE sub.code = %s AND s.day = %s AND s.start_time = %s AND s.end_time = %s
        """, (subject_code, day, start_time, end_time))
        return self.cursor.fetchone()
    except Exception as e:
        print(f"Error getting schedule by details: {e}")
        return None

def check_schedule_conflict(self, schedule_id, student_id):
    """
    Check if a schedule conflicts with student's existing schedules.
    Returns True if there's a conflict, False otherwise.
    """
    try:
        # Get the schedule details we want to check
        self.cursor.execute("""
            SELECT day, start_time, end_time
            FROM schedules
            WHERE id = %s
        """, (schedule_id,))
        schedule = self.cursor.fetchone()
        
        if not schedule:
            return False
        
        day, start_time, end_time = schedule
        
        # Get student's enrollment
        self.cursor.execute("""
            SELECT id FROM enrollments 
            WHERE student_id = %s 
            ORDER BY id DESC LIMIT 1
        """, (student_id,))
        enrollment = self.cursor.fetchone()
        
        if not enrollment:
            return False
        
        enrollment_id = enrollment[0]
        
        # Check for time conflicts on the same day
        self.cursor.execute("""
            SELECT COUNT(*)
            FROM enrollment_subjects es
            JOIN schedules s ON es.schedule_id = s.id
            WHERE es.enrollment_id = %s 
            AND s.day = %s
            AND s.id != %s
            AND (
                (s.start_time < %s AND s.end_time > %s) OR
                (s.start_time < %s AND s.end_time > %s) OR
                (s.start_time >= %s AND s.end_time <= %s) OR
                (s.start_time <= %s AND s.end_time >= %s)
            )
        """, (enrollment_id, day, schedule_id, end_time, start_time, 
              end_time, end_time, start_time, end_time, start_time, end_time))
        
        conflict_count = self.cursor.fetchone()[0]
        return conflict_count > 0
        
    except Exception as e:
        print(f"Error checking schedule conflict: {e}")
        return False

def get_schedules_by_section(self, section_id):
    """
    Get all schedules for a specific section with full details.
    Returns schedules with subject and section information.
    """
    try:
        self.cursor.execute("""
            SELECT s.id, s.subject_id, s.section_id, s.day, 
                   s.start_time, s.end_time,
                   sub.name as subject_name, sub.code as subject_code,
                   sec.name as section_name,
                   str.name as strand_name, str.code as strand_code,
                   sub.description, sub.code as subject_code_2
            FROM schedules s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN sections sec ON s.section_id = sec.id
            JOIN strands str ON sec.strand_id = str.id
            WHERE s.section_id = %s
            ORDER BY s.day, s.start_time
        """, (section_id,))
        return self.cursor.fetchall()
    except Exception as e:
        print(f"Error getting schedules by section: {e}")
        return []
if __name__ == '__main__':
    print("Starting manual database setup...")
    try:
        db_instance = Database()
        print("Database connected.")

        # 1. Create all tables
        print("Creating tables...")
        db_instance._create_tables()
        print("Tables created/verified.")

        # 2. Insert default data (including 'admin' user)
        print("Inserting default data...")
        db_instance.initialize_default_data()
        print("Default data inserted. Admin user created (Username: admin, Password: admin123).")

    except Exception as e:
        print(f"Manual setup failed: {e}")
    finally:
        if 'db_instance' in locals():
             db_instance.close()