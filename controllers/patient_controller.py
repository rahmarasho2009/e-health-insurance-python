from database.connection import get_connection
from models.patient import Patient


def create_patients_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            file_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            mobile_no TEXT NOT NULL,
            gender TEXT NOT NULL,
            birthday TEXT NOT NULL,
            insurance_company TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_patient(patient):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO patients (file_no, name, mobile_no, gender, birthday, insurance_company)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (patient.file_no, patient.name, patient.mobile_no, patient.gender, patient.birthday, patient.insurance_company))
    conn.commit()
    conn.close()

def get_all_patients():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT file_no, name, mobile_no, gender, birthday, insurance_company FROM patients")
    rows = cursor.fetchall()
    conn.close()
    return [Patient(*row) for row in rows]

def update_patient(file_no, name, mobile, gender, birthday, company):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE patients
        SET name=?, mobile_no=?, gender=?, birthday=?, insurance_company=?
        WHERE file_no=?
    """, (name, mobile, gender, birthday, company, file_no))
    conn.commit()
    conn.close()

def delete_patient(file_no):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE file_no=?", (file_no,))
    conn.commit()
    conn.close()
def search_patients_by_name(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT file_no, name, mobile_no, gender, birthday, insurance_company FROM patients WHERE name LIKE ?", ('%'+name+'%',))
    rows = cursor.fetchall()
    conn.close()
    return [Patient(*row) for row in rows]
