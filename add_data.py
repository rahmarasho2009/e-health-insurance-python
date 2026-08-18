import sqlite3
import os

db_path = "health_insurance.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
    INSERT INTO card_validity (patient_name, id_number, card_no, company_name, start_date, end_date)
    VALUES (?, ?, ?, ?, ?, ?)
""", ("رحمة احمد عبد الله", "4321561212", "428642", "المتخصصة للتأمين", "2026-01-01", "2026-12-31"))

conn.commit()
conn.close()
print("✅ تم إضافة بيانات تجريبية للجدول بنجاح.")