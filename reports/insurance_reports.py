from database.connection import get_connection


# 1) تقرير موافقة مفصل برقم المرجع
def report_approval_detail(approval_id: int) -> None:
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
        WHERE approval_id = ?
        """,
        (approval_id,),
    )
    a = cursor.fetchone()

    if not a:
        print("\nلا توجد موافقة بهذا الرقم.")
        conn.close()
        return

    cursor.execute(
        "SELECT name FROM patients WHERE file_no = ?",
        (a[1],),
    )
    p = cursor.fetchone()
    patient_name = p[0] if p else ""

    print("\n===== تقرير بالموافقة لعلاج مريض معين =====")
    print(f"Approval ID        : {a[0]}")
    print(f"Patient file number: {a[1]}   | Patient name : {patient_name}")
    print(f"Member ID          : {a[2]}   | Policy number: {a[3]}")
    print(f"Approval type      : {a[4]}   | Transaction type: {a[5]}")
    print(f"Visit type         : {a[6]}   | Department: {a[7]}")
    print(f"Gender             : {a[8]}   | Age: {a[9]}   | Nationality: {a[10]}")

    print("\n-- Diagnosis & Complaint --")
    print(f"Diagnosis code     : {a[20]}")
    print(f"Diagnosis desc.    : {a[21]}")
    print(f"Chief complaint    : {a[22]}")
    print(f"Significant signs  : {a[23]}")
    print(f"Other condition    : {a[24]}")

    print("\n-- Treatment & Comments --")
    print(f"Possible line of treatment      : {a[25]}")
    print(f"Provider comment on treatment   : {a[26]}")
    print(f"Comment on estimated cost       : {a[27]}")
    print(f"Provider additional information : {a[28]}")

    if a[4] == "DENTAL":
        print(f"Dental illness type            : {a[29]}")

    print("\n-- Cost & Status --")
    print(f"Estimated cost (SG)            : {a[30]}")
    print(f"Total requested cost (SG)      : {a[31]}")
    print(f"Approval status                : {a[32]}")
    print(f"Approval date                  : {a[33]}")
    print(f"Notes                          : {a[34]}")
    print(f"Linked eligibility_id          : {a[35]}")

    cursor.execute(
        """
        SELECT service_id, service_date, service_code,
               service_description, unit_type, unit_price,
               request_cost, tooth_no, comments
        FROM approval_services
        WHERE approval_id = ?
        ORDER BY service_id
        """,
        (approval_id,),
    )
    services = cursor.fetchall()
    conn.close()

    print("\n-- Optical / Services Details --")
    if not services:
        print("لا توجد خدمات مسجَّلة لهذه الموافقة.")
    else:
        for s in services:
            print(
                f"Service ID: {s[0]} | Date: {s[1]} | Code: {s[2]} | "
                f"Desc: {s[3]} | Unit: {s[4]} | Unit price: {s[5]} | "
                f"Request cost: {s[6]} | Tooth: {s[7]} | Comments: {s[8]}"
            )


# 2) ملخص موافقات مريض خلال فترة زمنية
def report_approval_summary_by_patient(file_no: str, from_date: str, to_date: str) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_no, name, member_id, policy_number
        FROM patients
        WHERE file_no = ?
        """,
        (file_no,),
    )
    p = cursor.fetchone()
    if not p:
        print("\nلم يتم العثور على مريض بهذا الرقم.")
        conn.close()
        return

    print("\n===== تقرير عن ملخص الموافقة خلال فترة زمنية =====")
    print(f"Patient Name      : {p[1]}")
    print(f"Patient File No   : {p[0]}")
    print(f"Member ID         : {p[2]}")
    print(f"Policy number     : {p[3]}")
    print(f"Period            : {from_date}  إلى  {to_date}")

    cursor.execute(
        """
        SELECT approval_id, approval_status, policy_number, approval_date
        FROM approval_requests
        WHERE patient_file_no = ?
          AND approval_date >= ?
          AND approval_date <= ?
        ORDER BY approval_date
        """,
        (file_no, from_date, to_date),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\nلا توجد موافقات في هذه الفترة لهذا المريض.")
        return

    print("\nApproval Number | Approval Status | Policy Number | Approval Date")
    print("---------------------------------------------------------------")
    for r in rows:
        print(f"{r[0]:14} | {r[1]:15} | {r[2]:12} | {r[3]}")


# 3) تقرير أهلية مريض
def report_eligibility_detail(eligibility_id: int) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT eligibility_id, patient_file_no, member_id, policy_number,
               payer, visit_date, visit_time, department_id,
               status, notes
        FROM eligibility_requests
        WHERE eligibility_id = ?
        """,
        (eligibility_id,),
    )
    e = cursor.fetchone()
    if not e:
        print("\nلا يوجد طلب أهلية بهذا الرقم.")
        conn.close()
        return

    patient_name = ""
    if e[1]:
        cursor.execute(
            "SELECT name FROM patients WHERE file_no = ?",
            (e[1],),
        )
        p = cursor.fetchone()
        if p:
            patient_name = p[0]

    conn.close()

    print("\n===== تقرير عن أهلية المريض للعلاج =====")
    print(f"Eligibility reference Number : {e[0]}")
    print(f"Status                       : {e[8]}")
    print(f"Member ID                    : {e[2]}")
    print(f"Policy Number                : {e[3]}")
    print(f"Member / Patient name        : {patient_name}")
    print(f"Payer / TPA                  : {e[4]}")
    print(f"Visit date/time              : {e[5]} {e[6]}")
    print(f"Department                   : {e[7]}")
    print(f"Message / Notes              : {e[9]}")


# 4) تقرير صلاحية بطاقة التأمين الصحي
# يفترض وجود الأعمدة التالية في patients:
# card_number, insurance_company, card_valid_from, card_valid_to
def report_insurance_card_validity(file_no: str) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            name,
            card_number,
            insurance_company,
            card_valid_from,
            card_valid_to
        FROM patients
        WHERE file_no = ?
        """,
        (file_no,),
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        print("\nلم يتم العثور على مريض بهذا الرقم.")
        return

    print("\n===== تقرير عن صلاحية بطاقة التأمين الصحي =====")
    print(f"اسم صاحب البطاقة      : {row[0]}")
    print(f"رقم البطاقة           : {row[1]}")
    print(f"شركة التأمين          : {row[2]}")
    print(f"صلاحية التأمين من      : {row[3]}")
    print(f"صلاحية التأمين إلى     : {row[4]}")
