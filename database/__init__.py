"""
Patient Controller - إدارة بيانات المرضى
"""
from database.connection import get_connection
from models.patient import Patient

def add_patient(patient):
    """إضافة مريض جديد لقاعدة البيانات"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO patients (file_no, name, mobile_no, gender, birthday, insurance_company)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (patient.file_no, patient.name, patient.mobile_no,
              patient.gender, patient.birthday, patient.insurance_company))
        conn.commit()
        print(f"✅ تم إضافة المريض: {patient.name}")
        return True
    except Exception as e:
        print(f"❌ خطأ في إضافة المريض: {e}")
        return False
    finally:
        conn.close()


def get_patient_by_file_no(file_no):
    """استرجاع معلومات مريض بناءً على رقم الملف"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM patients WHERE file_no = ?", (file_no,))
        row = cursor.fetchone()
        if row:
            return Patient(row[0], row[1], row[2], row[3], row[4], row[5])
        return None
    finally:
        conn.close()


def get_all_patients():
    """استرجاع جميع المرضى"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM patients")
        rows = cursor.fetchall()
        patients = []
        for row in rows:
            patients.append(Patient(row[0], row[1], row[2], row[3], row[4], row[5]))
        return patients
    finally:
        conn.close()


def update_patient(file_no, **kwargs):
    """تحديث معلومات مريض"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        fields = ", ".join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values()) + [file_no]
        cursor.execute(f"UPDATE patients SET {fields} WHERE file_no = ?", values)
        conn.commit()
        print(f"✅ تم تحديث بيانات المريض: {file_no}")
        return True
    except Exception as e:
        print(f"❌ خطأ في تحديث المريض: {e}")
        return False
    finally:
        conn.close()


def delete_patient(file_no):
    """حذف مريض"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM patients WHERE file_no = ?", (file_no,))
        conn.commit()
        print(f"✅ تم حذف المريض: {file_no}")
        return True
    except Exception as e:
        print(f"❌ خطأ في حذف المريض: {e}")
        return False
    finally:
        conn.close()
