from database import Database

def insert_strands(db):
    """Insert default strands"""
    strands = [
        ("ABM", "Accountancy, Business and Management", "Focused on business-related subjects"),
        ("STEM", "Science, Technology, Engineering, and Mathematics", "Focused on science and mathematics"),
        ("HUMSS", "Humanities and Social Sciences", "Focused on social sciences and humanities"),
        ("GAS", "General Academic Strand", "General academic studies")
    ]
    
    for code, name, description in strands:
        db.cursor.execute("""
            INSERT INTO strands (code, name, description) 
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE name=name
        """, (code, name, description))
    db.commit()
    print("✓ Strands inserted")

def insert_sections(db):
    """Insert default sections for each strand"""
    # First get strand IDs
    db.cursor.execute("SELECT id, code FROM strands")
    strands = db.cursor.fetchall()
    strand_dict = {strand[1]: strand[0] for strand in strands}
    
    sections = [
        # ABM Sections
        ("ABM-1A", strand_dict["ABM"], 40),
        ("ABM-1B", strand_dict["ABM"], 40),
        # STEM Sections
        ("STEM-1A", strand_dict["STEM"], 40),
        ("STEM-1B", strand_dict["STEM"], 40),
        # HUMSS Sections
        ("HUMSS-1A", strand_dict["HUMSS"], 40),
        ("HUMSS-1B", strand_dict["HUMSS"], 40),
        # GAS Sections
        ("GAS-1A", strand_dict["GAS"], 40),
        ("GAS-1B", strand_dict["GAS"], 40)
    ]
    
    for name, strand_id, max_students in sections:
        db.cursor.execute("""
            INSERT INTO sections (name, strand_id, max_students)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE strand_id=strand_id
        """, (name, strand_id, max_students))
    db.commit()
    print("✓ Sections inserted")

def insert_subjects(db):
    """Insert default subjects for each strand"""
    # Get strand IDs
    db.cursor.execute("SELECT id, code FROM strands")
    strands = db.cursor.fetchall()
    strand_dict = {strand[1]: strand[0] for strand in strands}
    
    # Core Subjects (Common to all strands)
    core_subjects = [
        ("ORAL-COM", "Oral Communication", "Develops speaking and listening skills", 3),
        ("ENGL-101", "English for Academic Purposes", "Academic writing and reading", 3),
        ("FILI-101", "Komunikasyon at Pananaliksik", "Filipino communication skills", 3),
        ("MATH-101", "General Mathematics", "Basic mathematics concepts", 3),
        ("PE-101", "Physical Education and Health", "Physical fitness and wellness", 2)
    ]
    
    # Strand-Specific Subjects
    strand_subjects = {
        "ABM": [
            ("ABM-101", "Business Mathematics", "Fundamentals of business calculations", 3),
            ("ABM-102", "Organization and Management", "Basic business organization", 3),
            ("ABM-103", "Business Economics", "Introduction to economics", 3),
            ("ABM-104", "Fundamentals of Accountancy", "Basic accounting principles", 3)
        ],
        "STEM": [
            ("STEM-101", "Pre-Calculus", "Advanced mathematics preparation", 3),
            ("STEM-102", "Basic Chemistry", "Fundamental chemistry concepts", 3),
            ("STEM-103", "Basic Physics", "Fundamental physics principles", 3),
            ("STEM-104", "Advanced Biology", "Advanced life science concepts", 3)
        ],
        "HUMSS": [
            ("HUMSS-101", "Introduction to World Religions", "Study of world religions", 3),
            ("HUMSS-102", "Creative Writing", "Advanced writing techniques", 3),
            ("HUMSS-103", "Philippine Politics", "Philippine political system", 3),
            ("HUMSS-104", "Social Science Theories", "Basic social theories", 3)
        ],
        "GAS": [
            ("GAS-101", "Understanding Culture", "Cultural studies", 3),
            ("GAS-102", "Research in Daily Life", "Basic research methods", 3),
            ("GAS-103", "Earth and Life Science", "Basic earth science", 3),
            ("GAS-104", "Empowerment Technologies", "Technology applications", 3)
        ]
    }
    
    # Insert core subjects
    for code, name, description, units in core_subjects:
        db.cursor.execute("""
            INSERT INTO subjects (code, name, strand_id, description, units)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE name=name
        """, (code, name, None, description, units))
    
    # Insert strand-specific subjects
    for strand_code, subjects in strand_subjects.items():
        strand_id = strand_dict[strand_code]
        for code, name, description, units in subjects:
            db.cursor.execute("""
                INSERT INTO subjects (code, name, strand_id, description, units)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE name=name
            """, (code, name, strand_id, description, units))
    
    db.commit()
    print("✓ Subjects inserted")

def insert_schedules(db):
    """Insert default schedules for each section"""
    # Get sections
    db.cursor.execute("SELECT id, name, strand_id FROM sections")
    sections = db.cursor.fetchall()
    
    # Get subjects
    db.cursor.execute("SELECT id, code, strand_id FROM subjects")
    subjects = db.cursor.fetchall()
    
    # Time slots with proper AM/PM format
    time_slots = [
        ("Monday", "07:30 AM", "08:30 AM"),
        ("Monday", "08:30 AM", "09:30 AM"),
        ("Monday", "10:00 AM", "11:00 AM"),
        ("Monday", "11:00 AM", "12:00 PM"),
        ("Monday", "01:00 PM", "02:00 PM"),
        ("Monday", "02:00 PM", "03:00 PM"),
        ("Tuesday", "07:30 AM", "08:30 AM"),
        ("Tuesday", "08:30 AM", "09:30 AM"),
        ("Tuesday", "10:00 AM", "11:00 AM"),
        ("Tuesday", "11:00 AM", "12:00 PM"),
        ("Tuesday", "01:00 PM", "02:00 PM"),
        ("Tuesday", "02:00 PM", "03:00 PM"),
        ("Wednesday", "07:30 AM", "08:30 AM"),
        ("Wednesday", "08:30 AM", "09:30 AM"),
        ("Wednesday", "10:00 AM", "11:00 AM"),
        ("Wednesday", "11:00 AM", "12:00 PM"),
        ("Wednesday", "01:00 PM", "02:00 PM"),
        ("Wednesday", "02:00 PM", "03:00 PM"),
        ("Thursday", "07:30 AM", "08:30 AM"),
        ("Thursday", "08:30 AM", "09:30 AM"),
        ("Thursday", "10:00 AM", "11:00 AM"),
        ("Thursday", "11:00 AM", "12:00 PM"),
        ("Thursday", "01:00 PM", "02:00 PM"),
        ("Thursday", "02:00 PM", "03:00 PM"),
        ("Friday", "07:30 AM", "08:30 AM"),
        ("Friday", "08:30 AM", "09:30 AM"),
        ("Friday", "10:00 AM", "11:00 AM"),
        ("Friday", "11:00 AM", "12:00 PM"),
        ("Friday", "01:00 PM", "02:00 PM"),
        ("Friday", "02:00 PM", "03:00 PM")
    ]
    
    schedule_count = 0
    
    # Create schedules for each section
    for section_id, section_name, section_strand_id in sections:
        # Get subjects for this section (core + strand-specific)
        section_subjects = [s for s in subjects if s[2] is None or s[2] == section_strand_id]
        
        time_slot_index = 0
        
        # Assign schedules to subjects
        for subject in section_subjects:
            if time_slot_index >= len(time_slots):
                break  # No more time slots available
                
            subject_id = subject[0]
            day, start_time, end_time = time_slots[time_slot_index]
            
            try:
                db.cursor.execute("""
                    INSERT INTO schedules (subject_id, section_id, day, start_time, end_time)
                    VALUES (%s, %s, %s, %s, %s)
                """, (subject_id, section_id, day, start_time, end_time))
                schedule_count += 1
                time_slot_index += 1
            except Exception as e:
                print(f"  Warning: Could not insert schedule for subject {subject[1]}: {e}")
                time_slot_index += 1
                continue
    
    db.commit()
    print(f"✓ {schedule_count} schedules inserted")

def main():
    """Main function to insert all data"""
    db = Database()
    
    try:
        print("\n=== Starting Data Insertion ===\n")
        
        print("1. Inserting strands...")
        insert_strands(db)
        
        print("2. Inserting sections...")
        insert_sections(db)
        
        print("3. Inserting subjects...")
        insert_subjects(db)
        
        print("4. Inserting schedules...")
        insert_schedules(db)
        
        print("\n=== All data inserted successfully! ===\n")
        
        # Show summary
        db.cursor.execute("SELECT COUNT(*) FROM strands")
        print(f"Total Strands: {db.cursor.fetchone()[0]}")
        
        db.cursor.execute("SELECT COUNT(*) FROM sections")
        print(f"Total Sections: {db.cursor.fetchone()[0]}")
        
        db.cursor.execute("SELECT COUNT(*) FROM subjects")
        print(f"Total Subjects: {db.cursor.fetchone()[0]}")
        
        db.cursor.execute("SELECT COUNT(*) FROM schedules")
        print(f"Total Schedules: {db.cursor.fetchone()[0]}")
        
    except Exception as e:
        print(f"\n❌ Error inserting data: {e}")
        db.db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()