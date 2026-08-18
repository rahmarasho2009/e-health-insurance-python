from typing import List, Dict, Any
from database.connection import get_connection


def create_eligibility_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS eligibility_requests (
            eligibility_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_file_no TEXT,         -- يمكن تركه فارغًا لو الطلب بالعضو فقط
            member_id TEXT NOT NULL,
            policy_number TEXT NOT NULL,
            payer TEXT,                   -- شركة التأمين / TPA
            visit_date TEXT,              -- yyyy-mm-dd
            visit_time TEXT,              -- HH:MM:SS
            department_id TEXT,
            status TEXT,                  -- Pending / Confirmed / Rejected ...
            notes TEXT
        );
        """
    )
    conn.commit()
    conn.close()


def add_eligibility_request(
    member_id: str,
    policy_number: str,
    payer: str,
    visit_date: str,
    visit_time: str,
    department_id: str,
    patient_file_no: str = "",
    status: str = "Pending",
    notes: str = "",
    policy_application_id: int | None = None,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO eligibility_requests
        (patient_file_no, member_id, policy_number, payer,
         visit_date, visit_time, department_id, status, notes,
         policy_application_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            patient_file_no,
            member_id,
            policy_number,
            payer,
            visit_date,
            visit_time,
            department_id,
            status,
            notes,
            policy_application_id,
        ),
    )

    conn.commit()
    conn.close()

def get_eligibility_by_member(member_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT eligibility_id, patient_file_no, member_id, policy_number,
               payer, visit_date, visit_time, department_id, status, notes
        FROM eligibility_requests
        WHERE member_id = ?
        ORDER BY visit_date DESC, visit_time DESC;
        """,
        (member_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    results: List[Dict[str, Any]] = []
    for r in rows:
        results.append(
            {
                "eligibility_id": r[0],
                "patient_file_no": r[1],
                "member_id": r[2],
                "policy_number": r[3],
                "payer": r[4],
                "visit_date": r[5],
                "visit_time": r[6],
                "department_id": r[7],
                "status": r[8],
                "notes": r[9],
            }
        )
    return results
