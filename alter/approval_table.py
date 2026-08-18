from database.connection import get_connection

if __name__ == "__main__":
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        ALTER TABLE approval_requests
        ADD COLUMN eligibility_id INTEGER;
        """
    )
    conn.commit()
    conn.close()
    print("تمت إضافة العمود eligibility_id إلى جدول approval_requests")
