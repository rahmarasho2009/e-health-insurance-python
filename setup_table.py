import sqlite3
import os

# المسار المباشر لقاعدة البيانات بناءً على هيكلية مشروعك
db_path = os.path.join("database", "health_insurance.db")

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS card_validity (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        id_number TEXT,
        card_no TEXT,
        company_name TEXT,
       
    )
""")
conn.commit()
conn.close()

print(f"✅ تم إنشاء الجدول في المسار: {os.path.abspath(db_path)}")