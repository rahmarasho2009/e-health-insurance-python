from database.connection import get_connection

def add_column_policy_application_id():
    conn = get_connection()
    c = conn.cursor()

    # إضافة العمود إذا لم يكن موجودًا
    c.execute("""
        ALTER TABLE eligibility_requests
        ADD COLUMN policy_application_id INTEGER
    """)

    conn.commit()
    conn.close()
    print("تمت إضافة العمود policy_application_id إلى جدول eligibility_requests.")

if __name__ == "__main__":
    add_column_policy_application_id()
