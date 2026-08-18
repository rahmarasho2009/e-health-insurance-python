import sqlite3
import os

# تحديد مسار قاعدة البيانات بدقة
db_path = os.path.join("database", "health_insurance.db")

try:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # الاستعلام عن الجداول
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cur.fetchall()

    print("الجداول الموجودة في قاعدة البيانات:")
    found = False
    for table in tables:
        print(f"- {table[0]}")
        if table[0] == 'card_validity':
            found = True

    if found:
        print("\n✅ الجدول 'card_validity' موجود!")
    else:
        print("\n❌ الجدول 'card_validity' غير موجود في قاعدة البيانات.")

    conn.close()
except Exception as e:
    print(f"حدث خطأ: {e}")