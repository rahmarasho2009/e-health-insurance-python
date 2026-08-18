from database.connection import get_connection

conn = get_connection()
c = conn.cursor()

# حذف كل الشركات القديمة
c.execute("DELETE FROM insurance_companies")

conn.commit()
conn.close()

print("تم حذف جميع شركات التأمين.")
