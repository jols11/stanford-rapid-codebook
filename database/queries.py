# database/queries.py
import sqlite3
import os

def get_connection():
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "rapid.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # Auto-initialize table schema if missing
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
    return conn

def search_questions(keyword="", survey_type="All Surveys", module="All", limit=100):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM questions WHERE 1=1"
    params = []
    
    if survey_type != "All Surveys":
        query += " AND survey_type = ?"
        params.append("Early Childhood" if "Early" in survey_type else "Childcare")
        
    if module and module != "All":
        query += " AND module = ?"
        params.append(module)
        
    if keyword:
        query += " AND (variable_name LIKE ? OR question_text LIKE ? OR notes LIKE ?)"
        term = f"%{keyword}%"
        params.extend([term, term, term])
        
    query += " LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_all_modules():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT module FROM questions WHERE module IS NOT NULL AND module != '' ORDER BY module")
    modules = [row['module'] for row in cursor.fetchall()]
    conn.close()
    return modules