# database/import_codebook.py
import sqlite3
import pandas as pd
import os

def import_all_codebooks():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    data_dir = os.path.join(base_dir, "data")
    db_path = os.path.join(data_dir, "rapid.db")
    os.makedirs(data_dir, exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop table to ensure clean refresh
    cursor.execute("DROP TABLE IF EXISTS questions")
    cursor.execute("""
        CREATE TABLE questions (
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

    datasets = [
        ("RAPID-EC Codebook July 2023.xlsx", "Early Childhood"),
        ("RAPID-CC Codebook July 2023.xlsx", "Childcare")
    ]

    total_inserted = 0

    for file_name, survey_type in datasets:
        # Check in root and data directory
        file_path = file_name if os.path.exists(file_name) else os.path.join(data_dir, file_name)

        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            continue

        print(f"Loading {file_name}...")
        xls = pd.ExcelFile(file_path)

        # Build module mapping from Index sheet
        abbr_to_module = {}
        if 'Index' in xls.sheet_names:
            index_df = pd.read_excel(xls, sheet_name='Index')
            mod_col = 'Module' if 'Module' in index_df.columns else ('Domain' if 'Domain' in index_df.columns else None)
            if mod_col and 'Variable Abbreviation' in index_df.columns:
                for _, irow in index_df.iterrows():
                    ab = str(irow['Variable Abbreviation']).strip()
                    mo = str(irow[mod_col]).strip()
                    if ab and mo and ab != 'nan':
                        abbr_to_module[ab.lower()] = mo

        codebook_df = pd.read_excel(xls, sheet_name='Codebook')

        for _, row in codebook_df.iterrows():
            var_name = str(row.get('Variable Name', '')).strip()
            q_text = str(row.get('Question', '')).strip()

            if not var_name or var_name == 'nan' or not q_text or q_text == 'nan':
                continue

            # Prefix mapping to module family
            prefix = var_name.split('_')[0].lower()
            module_name = abbr_to_module.get(prefix, prefix.upper())

            # Handle varied column names
            display_logic = str(row.get('Display Logic', ''))
            
            notes = ''
            for key in row.keys():
                if 'note' in str(key).lower():
                    notes = str(row[key])
                    break

            last_fielded = ''
            for key in row.keys():
                if 'last survey' in str(key).lower() or 'last' in str(key).lower():
                    last_fielded = str(row[key])
                    break

            cursor.execute("""
                INSERT OR REPLACE INTO questions 
                (variable_name, question_text, module, survey_type, last_survey_fielded, display_logic, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (var_name, q_text, module_name, survey_type, last_fielded, display_logic, notes))
            
            total_inserted += 1

    conn.commit()
    conn.close()
    print(f"SUCCESS: Total questions saved to database: {total_inserted}")

if __name__ == "__main__":
    import_all_codebooks()