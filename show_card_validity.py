import sqlite3
from pathlib import Path

db_path = Path("database") / "health_insurance.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
    SELECT id, patient_name, id_number, card_no, company_name, start_date, end_date
    FROM card_validity
""")
rows = cur.fetchall()

print("عدد السجلات:", len(rows))
for row in rows:
    print(row)

conn.close()