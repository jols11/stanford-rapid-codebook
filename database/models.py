# database/models.py
import sqlite3

def init_db(db_path="data/rapid.db"):
    """
    Initializes the SQLite database table for storing survey questions.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            variable_name TEXT UNIQUE,
            question_text TEXT,
            module TEXT,
            survey_type TEXT,
            last_survey_fielded TEXT,
            display_logic TEXT,
            notes TEXT
        )
    """)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")