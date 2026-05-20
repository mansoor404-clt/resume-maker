import mysql.connector
from mysql.connector import Error

try:
    # Connect to MySQL without specifying a database
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password=''  # Leave empty if no password
    )
    
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS resumeai_db")
    print("✓ Database 'resumeai_db' created successfully!")
    cursor.close()
    conn.close()
    
except Error as e:
    print(f"✗ Error: {e}")
    print("MySQL might not be running. Start MySQL and try again.")
