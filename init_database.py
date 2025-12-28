import mysql.connector
import pymysql
pymysql.install_as_MySQLdb()
from config import DB_CONFIG
from database import Database

def create_database():
    """Create the database if it doesn't exist"""
    # Create a connection without database selected
    config = DB_CONFIG.copy()
    config.pop('database', None)  # Remove database from config
    
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS shs_enrollment")
        print("Database 'shs_enrollment' created successfully.")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"Error creating database: {e}")
        raise

def initialize_database():
    """Initialize database with tables and default data"""
    try:
        # Create database instance
        db = Database()
        
        # Create tables (this will also initialize default data)
        db._create_tables()
        
        print("Database tables created and initialized successfully.")
        db.close()
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

if __name__ == "__main__":
    try:
        print("Starting database initialization...")
        create_database()
        initialize_database()
        print("Database setup completed successfully!")
        
    except Exception as e:
        print(f"Setup failed: {e}")
