from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

from database.connection import get_connection   # نفس ما يستعمله app.py عبر init_db_ops


def seed_companies():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS insurance_companies (
            company_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            logo_url TEXT,
            description TEXT,
            is_active INTEGER NOT NULL DEFAULT 1
        )
        """
    )

    cur.execute("SELECT company_id FROM insurance_companies WHERE company_id = 1")
    row = cur.fetchone()

    if not row:
        cur.execute(
            """
            INSERT INTO insurance_companies
                (company_id, name, logo_url, description, is_active)
            VALUES
                (1, ?, ?, ?, 1)
            """,
            ("شركة التأمين التجريبية", None, "شركة افتراضية للاختبار."),
        )
        print("تم إنشاء الشركة رقم 1.")
    else:
        print("الشركة رقم 1 موجودة مسبقًا.")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_companies()
