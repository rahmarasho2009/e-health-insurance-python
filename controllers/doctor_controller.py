"""
Doctor Controller - إدارة بيانات الأطباء
"""

from database.connection import get_connection
from models.doctor import Doctor

def create_doctors_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            doctor_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_doctor(doctor):
    """إضافة طبيب جديد لقاعدة البيانات"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO doctors (doctor_id, name, specialty, phone)
            VALUES (?, ?, ?, ?)
        """, (doctor.doctor_id, doctor.name, doctor.specialty, doctor.phone))
        conn.commit()
        print(f"✅ تم إضافة الطبيب: {doctor.name}")
        return True
    except Exception as e:
        print(f"❌ خطأ في إضافة الطبيب: {e}")
        return False
    finally:
        conn.close()

def get_doctor_by_id(doctor_id):
    """استرجاع طبيب حسب الرقم"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM doctors WHERE doctor_id = ?", (doctor_id,))
        row = cursor.fetchone()
        if row:
            return Doctor(row[0], row[1], row[2], row[3])
        return None
    finally:
        conn.close()

def get_all_doctors():
    """استرجاع جميع الأطباء"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM doctors")
        rows = cursor.fetchall()
        doctors = []
        for row in rows:
            doctors.append(Doctor(row[0], row[1], row[2], row[3]))
        return doctors
    finally:
        conn.close()

def update_doctor(doctor_id, name, specialty, phone):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE doctors
        SET name=?, specialty=?, phone=?
        WHERE doctor_id=?
    """, (name, specialty, phone, doctor_id))
    conn.commit()
    conn.close()

def delete_doctor(doctor_id):
    """حذف طبيب من قاعدة البيانات"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM doctors WHERE doctor_id = ?", (doctor_id,))
        conn.commit()
        print(f"✅ تم حذف الطبيب: {doctor_id}")
        return True
    except Exception as e:
        print(f"❌ خطأ في حذف الطبيب: {e}")
        return False
    finally:
        conn.close()
def search_doctors_by_name(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT doctor_id, name, specialty, phone FROM doctors WHERE name LIKE ?", ('%' + name + '%',))
    rows = cursor.fetchall()
    conn.close()
    return [Doctor(*row) for row in rows]
