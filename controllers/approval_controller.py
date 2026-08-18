
from typing import List, Dict, Any
from database.connection import get_connection

# =========================
# جداول الموافقات
# =========================

def create_approval_table() -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS approval_requests (
            approval_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_file_no  TEXT    NOT NULL,
            member_id        TEXT,
            policy_number    TEXT,
            approval_type    TEXT,
            transaction_type TEXT,
            visit_type       TEXT,
            department       TEXT,

            -- بيانات المريض والطبيب
            gender           TEXT,
            age              INTEGER,
            nationality      TEXT,
            physician_code   TEXT,
            physician_id     TEXT,
            physician_category TEXT,

            -- العلامات الحيوية ومدة المرض
            duration_of_illness INTEGER,
            temp             REAL,
            bp               TEXT,
            pulse            INTEGER,
            resp_rate        INTEGER,
            weight           REAL,

            -- التشخيص والوصف
            diagnosis_code   TEXT,
            diagnosis_description TEXT,

            -- حقول نصية عامة
            chief_complaint  TEXT,
            significant_signs TEXT,
            other_condition  TEXT,
            possible_line_of_treatment TEXT,
            provider_comment_on_treatment TEXT,
            provider_comments_on_estimated_cost TEXT,
            provider_additional_info TEXT,

            -- حقل إضافي خاص بـ Dental
            dental_illness_type TEXT,

            -- التكلفة وحالة الموافقة
            estimated_cost   REAL,
            total_cost       REAL,
            approval_status  TEXT,
            approval_date    TEXT,
            notes            TEXT,
            eligibility_id   INTEGER
        );
        """
    )
    conn.commit()
    conn.close()


def create_approval_services_table() -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS approval_services (
            service_id          INTEGER PRIMARY KEY AUTOINCREMENT,
            approval_id         INTEGER NOT NULL,
            service_date        TEXT,
            service_code        TEXT,
            service_description TEXT,
            unit_type           TEXT,
            unit_price          REAL,
            request_cost        REAL,
            tooth_no            TEXT,
            comments            TEXT,
            FOREIGN KEY (approval_id) REFERENCES approval_requests(approval_id)
        );
        """
    )
    conn.commit()
    conn.close()


# =========================
# تحويل الصفوف لقواميس
# =========================

def _row_to_dict(row) -> Dict[str, Any]:
    return {
        "approval_id": row[0],
        "patient_file_no": row[1],
        "member_id": row[2],
        "policy_number": row[3],
        "approval_type": row[4],
        "transaction_type": row[5],
        "visit_type": row[6],
        "department": row[7],

        "gender": row[8],
        "age": row[9],
        "nationality": row[10],
        "physician_code": row[11],
        "physician_id": row[12],
        "physician_category": row[13],

        "duration_of_illness": row[14],
        "temp": row[15],
        "bp": row[16],
        "pulse": row[17],
        "resp_rate": row[18],
        "weight": row[19],

        "diagnosis_code": row[20],
        "diagnosis_description": row[21],

        "chief_complaint": row[22],
        "significant_signs": row[23],
        "other_condition": row[24],
        "possible_line_of_treatment": row[25],
        "provider_comment_on_treatment": row[26],
        "provider_comments_on_estimated_cost": row[27],
        "provider_additional_info": row[28],

        "dental_illness_type": row[29],

        "estimated_cost": row[30],
        "total_cost": row[31],
        "approval_status": row[32],
        "approval_date": row[33],
        "notes": row[34],
        "eligibility_id": row[35],
    }


# =========================
# دوال الموافقات
# =========================

def add_approval(
    patient_file_no: str,
    member_id: str,
    policy_number: str,
    approval_type: str,
    transaction_type: str,
    visit_type: str,
    department: str,

    gender: str,
    age: int,
    nationality: str,
    physician_code: str,
    physician_id: str,
    physician_category: str,

    duration_of_illness: int,
    temp: float,
    bp: str,
    pulse: int,
    resp_rate: int,
    weight: float,

    diagnosis_code: str,
    diagnosis_description: str,

    chief_complaint: str,
    significant_signs: str,
    other_condition: str,
    possible_line_of_treatment: str,
    provider_comment_on_treatment: str,
    provider_comments_on_estimated_cost: str,
    provider_additional_info: str,
    dental_illness_type: str,

    estimated_cost: float,
    total_cost: float,
    approval_status: str,
    approval_date: str,
    notes: str = "",
    eligibility_id: int | None = None,
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO approval_requests
        (
            patient_file_no, member_id, policy_number,
            approval_type, transaction_type, visit_type, department,
            gender, age, nationality,
            physician_code, physician_id, physician_category,
            duration_of_illness, temp, bp, pulse, resp_rate, weight,
            diagnosis_code, diagnosis_description,
            chief_complaint, significant_signs, other_condition,
            possible_line_of_treatment, provider_comment_on_treatment,
            provider_comments_on_estimated_cost, provider_additional_info,
            dental_illness_type,
            estimated_cost, total_cost,
            approval_status, approval_date, notes, eligibility_id
        )
        VALUES (
            ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?,
            ?, ?, ?,
            ?, ?, ?, ?, ?, ?,
            ?, ?,
            ?, ?, ?,
            ?, ?, ?, ?,
            ?,
            ?, ?,
            ?, ?, ?, ?
        );
        """,
        (
            patient_file_no,
            member_id,
            policy_number,
            approval_type,
            transaction_type,
            visit_type,
            department,
            gender,
            age,
            nationality,
            physician_code,
            physician_id,
            physician_category,
            duration_of_illness,
            temp,
            bp,
            pulse,
            resp_rate,
            weight,
            diagnosis_code,
            diagnosis_description,
            chief_complaint,
            significant_signs,
            other_condition,
            possible_line_of_treatment,
            provider_comment_on_treatment,
            provider_comments_on_estimated_cost,
            provider_additional_info,
            dental_illness_type,
            estimated_cost,
            total_cost,
            approval_status,
            approval_date,
            notes,
            eligibility_id,
        ),
    )
    approval_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return approval_id


def get_all_approvals() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            approval_id, patient_file_no, member_id, policy_number,
            approval_type, transaction_type, visit_type, department,
            gender, age, nationality,
            physician_code, physician_id, physician_category,
            duration_of_illness, temp, bp, pulse, resp_rate, weight,
            diagnosis_code, diagnosis_description,
            chief_complaint, significant_signs, other_condition,
            possible_line_of_treatment, provider_comment_on_treatment,
            provider_comments_on_estimated_cost, provider_additional_info,
            dental_illness_type,
            estimated_cost, total_cost,
            approval_status, approval_date, notes, eligibility_id
        FROM approval_requests
        ORDER BY approval_date DESC;
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_approvals_by_patient(patient_file_no: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            approval_id, patient_file_no, member_id, policy_number,
            approval_type, transaction_type, visit_type, department,
            gender, age, nationality,
            physician_code, physician_id, physician_category,
            duration_of_illness, temp, bp, pulse, resp_rate, weight,
            diagnosis_code, diagnosis_description,
            chief_complaint, significant_signs, other_condition,
            possible_line_of_treatment, provider_comment_on_treatment,
            provider_comments_on_estimated_cost, provider_additional_info,
            dental_illness_type,
            estimated_cost, total_cost,
            approval_status, approval_date, notes, eligibility_id
        FROM approval_requests
        WHERE patient_file_no = ?
        ORDER BY approval_id DESC;
        """,
        (patient_file_no,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


# =========================
# دوال خدمات الموافقة
# =========================

def add_approval_service(
    approval_id: int,
    service_date: str,
    service_code: str,
    service_description: str,
    unit_type: str,
    unit_price: float,
    request_cost: float,
    tooth_no: str = "",
    comments: str = "",
) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO approval_services
        (approval_id, service_date, service_code, service_description,
         unit_type, unit_price, request_cost, tooth_no, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            approval_id,
            service_date,
            service_code,
            service_description,
            unit_type,
            unit_price,
            request_cost,
            tooth_no,
            comments,
        ),
    )
    conn.commit()
    conn.close()


def get_services_by_approval(approval_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT service_id, approval_id, service_date, service_code,
               service_description, unit_type, unit_price,
               request_cost, tooth_no, comments
        FROM approval_services
        WHERE approval_id = ?
        ORDER BY service_id ASC;
        """,
        (approval_id,),
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "service_id": r[0],
            "approval_id": r[1],
            "service_date": r[2],
            "service_code": r[3],
            "service_description": r[4],
            "unit_type": r[5],
            "unit_price": r[6],
            "request_cost": r[7],
            "tooth_no": r[8],
            "comments": r[9],
        }
        for r in rows
    ]
