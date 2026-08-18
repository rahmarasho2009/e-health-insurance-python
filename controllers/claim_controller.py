# claim_controller.py

from typing import List, Dict, Tuple
from database.connection import get_connection

# =========================
# تهيئة جداول المطالبات
# =========================

def init_claims_schema() -> None:
    """
    إنشاء / تحديث جداول المطالبات:
    - claims      : رأس المطالبة
    - claim_items : البنود (خدمات / أدوية)
    """
    conn = get_connection()
    cur = conn.cursor()

    # جدول المطالبات الرئيسي
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS claims (
            claim_id         TEXT PRIMARY KEY,
            patient_file_no  TEXT NOT NULL,
            claim_date       TEXT NOT NULL,
            claim_type       TEXT NOT NULL,     -- TREATMENT أو DRUG
            company          TEXT,
            incur_degree     TEXT,
            payer            TEXT,
            doctor_code      TEXT,
            doctor_name      TEXT,
            deduction_percent REAL,
            total_amount     REAL NOT NULL,
            status           TEXT NOT NULL
        );
        """
    )

    # جدول بنود المطالبة
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS claim_items (
            item_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id     TEXT NOT NULL,
            item_type    TEXT NOT NULL,        -- SERVICE أو DRUG
            dru_code     TEXT,
            description  TEXT,
            dosage       TEXT,
            freq_intake  TEXT,
            duration     TEXT,
            qty          REAL,
            gross        REAL,
            discount     REAL,
            amount       REAL NOT NULL,
            FOREIGN KEY (claim_id) REFERENCES claims (claim_id) ON DELETE CASCADE
        );
        """
    )

    conn.commit()
    conn.close()


# =========================
# دوال على جدول claims
# =========================

def add_claim(
    claim_id: str,
    patient_file_no: str,
    claim_date: str,
    claim_type: str,        # "TREATMENT" أو "DRUG"
    company: str,
    incur_degree: str,
    payer: str,
    doctor_code: str,
    doctor_name: str,
    deduction_percent: float,
    total_amount: float,
    status: str,            # SUBMITTED / PAID / REJECTED ...
) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO claims (
            claim_id, patient_file_no, claim_date, claim_type,
            company, incur_degree, payer,
            doctor_code, doctor_name, deduction_percent,
            total_amount, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            claim_id,
            patient_file_no,
            claim_date,
            claim_type,
            company,
            incur_degree,
            payer,
            doctor_code,
            doctor_name,
            deduction_percent,
            total_amount,
            status,
        ),
    )
    conn.commit()
    conn.close()

def get_all_claims() -> List[Dict[str, object]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT claim_id, patient_file_no, claim_date, claim_type,
               company, incur_degree, payer,
               doctor_code, doctor_name, deduction_percent,
               total_amount, status
        FROM claims
        ORDER BY claim_date DESC, claim_id;
        """
    )
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "claim_id": r[0],
            "patient_file_no": r[1],
            "claim_date": r[2],
            "claim_type": r[3],
            "company": r[4],
            "incur_degree": r[5],
            "payer": r[6],
            "doctor_code": r[7],
            "doctor_name": r[8],
            "deduction_percent": r[9],
            "total_amount": r[10],
            "status": r[11],
        }
        for r in rows
    ]


def search_claims_by_id(claim_id: str) -> List[Dict[str, object]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT claim_id, patient_file_no, claim_date, claim_type,
               company, incur_degree, payer,
               doctor_code, doctor_name, deduction_percent,
               total_amount, status
        FROM claims
        WHERE claim_id LIKE ?
        ORDER BY claim_date DESC;
        """,
        (f"%{claim_id}%",),
    )
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "claim_id": r[0],
            "patient_file_no": r[1],
            "claim_date": r[2],
            "claim_type": r[3],
            "company": r[4],
            "incur_degree": r[5],
            "payer": r[6],
            "doctor_code": r[7],
            "doctor_name": r[8],
            "deduction_percent": r[9],
            "total_amount": r[10],
            "status": r[11],
        }
        for r in rows
    ]


def search_claims_by_status(status_part: str) -> List[Dict[str, object]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT claim_id, patient_file_no, claim_date, claim_type,
               company, incur_degree, payer,
               doctor_code, doctor_name, deduction_percent,
               total_amount, status
        FROM claims
        WHERE status LIKE ?
        ORDER BY claim_date DESC;
        """,
        (f"%{status_part}%",),
    )
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "claim_id": r[0],
            "patient_file_no": r[1],
            "claim_date": r[2],
            "claim_type": r[3],
            "company": r[4],
            "incur_degree": r[5],
            "payer": r[6],
            "doctor_code": r[7],
            "doctor_name": r[8],
            "deduction_percent": r[9],
            "total_amount": r[10],
            "status": r[11],
        }
        for r in rows
    ]


# =========================
# دوال على جدول claim_items
# =========================

def add_claim_item(
    claim_id: str,
    item_type: str,
    dru_code: str,
    description: str,
    dosage: str,
    freq_intake: str,
    duration: str,
    qty: float,
    gross: float,
    discount: float,
    amount: float,
) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO claim_items (
            claim_id, item_type, dru_code, description,
            dosage, freq_intake, duration,
            qty, gross, discount, amount
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            claim_id,
            item_type,
            dru_code,
            description,
            dosage,
            freq_intake,
            duration,
            qty,
            gross,
            discount,
            amount,
        ),
    )
    conn.commit()
    conn.close()


def get_claim_with_items(claim_id: str) -> Tuple[Dict[str, object], List[Dict[str, object]]]:
    """إرجاع رأس المطالبة مع البنود."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT claim_id, patient_file_no, claim_date, claim_type,
               company, incur_degree, payer,
               doctor_code, doctor_name, deduction_percent,
               total_amount, status
        FROM claims
        WHERE claim_id = ?;
        """,
        (claim_id,),
    )
    head = cur.fetchone()

    cur.execute(
        """
        SELECT item_id, item_type, dru_code, description,
               dosage, freq_intake, duration,
               qty, gross, discount, amount
        FROM claim_items
        WHERE claim_id = ?
        ORDER BY item_id;
        """,
        (claim_id,),
    )
    items_rows = cur.fetchall()
    conn.close()

    claim_dict = (
        {
            "claim_id": head[0],
            "patient_file_no": head[1],
            "claim_date": head[2],
            "claim_type": head[3],
            "company": head[4],
            "incur_degree": head[5],
            "payer": head[6],
            "doctor_code": head[7],
            "doctor_name": head[8],
            "deduction_percent": head[9],
            "total_amount": head[10],
            "status": head[11],
        }
        if head
        else {}
    )

    items = [
        {
            "item_id": r[0],
            "item_type": r[1],
            "dru_code": r[2],
            "description": r[3],
            "dosage": r[4],
            "freq_intake": r[5],
            "duration": r[6],
            "qty": r[7],
            "gross": r[8],
            "discount": r[9],
            "amount": r[10],
        }
        for r in items_rows
    ]

    return claim_dict, items
