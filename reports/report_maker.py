from controllers.claim_controller import get_all_claims
from controllers.patient_controller import get_all_patients
from database.connection import get_connection
import csv


# 1) تقرير المرضى حسب شركة التأمين (تجميع مبسط)
def report_patients_by_company():
    patients = get_all_patients()
    companies = {}
    for p in patients:
        companies.setdefault(p.insurance_company, []).append(p)

    print("\n-- المرضى حسب شركة التأمين --")
    if not companies:
        print("لا يوجد مرضى في النظام.")
        return

    for company, pats in companies.items():
        print(f"{company}: عدد المرضى = {len(pats)}")
        for p in pats:
            print(f"    {p.file_no} {p.name}")


# 2) تقرير المطالبات الشهرية (اختياري)
def report_monthly_claims():
    claims = get_all_claims()
    months = {}
    for c in claims:
        month = c.claim_date[:7]  # yyyy-mm
        months.setdefault(month, []).append(float(c.amount))

    print("\n-- تقرير المطالبات الشهرية --")
    if not months:
        print("لا توجد مطالبات في النظام.")
        return

    for month, amounts in months.items():
        print(f"{month}: عدد المطالبات = {len(amounts)}, إجمالي المبالغ = {sum(amounts)}")


# 3) تقرير شامل للمطالبات حسب الشركة والحالة
def report_claims_summary():
    conn = get_connection()
    cursor = conn.cursor()

    print("\n------ إجمالي المطالبات حسب الشركة والحالة ------")
    query = """
        SELECT p.insurance_company, c.status, COUNT(*), SUM(c.amount)
        FROM claims c
        JOIN patients p ON c.patient_file_no = p.file_no
        GROUP BY p.insurance_company, c.status
        ORDER BY p.insurance_company, c.status
    """
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()

    if not results:
        print("لا توجد بيانات مطالبات لعرضها.")
        return

    for row in results:
        print(f"الشركة: {row[0]} | الحالة: {row[1]} | العدد: {row[2]} | الإجمالي: {row[3]}")


# 4) تقرير المطالبات حسب الحالة فقط
def report_claims_by_status():
    conn = get_connection()
    cursor = conn.cursor()

    print("\n------ المطالبات حسب الحالة ------")
    query = """
        SELECT status, COUNT(*), SUM(amount)
        FROM claims
        GROUP BY status
    """
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()

    if not results:
        print("لا توجد مطالبات في النظام.")
        return

    for row in results:
        print(f"الحالة: {row[0]} | عدد المطالبات: {row[1]} | الإجمالي: {row[2]}")


# 5) تقرير بيانات مريض واحد
def report_patient_profile(file_no):
    conn = get_connection()
    cursor = conn.cursor()

    print(f"\n------ بيانات المريض رقم ملفه: {file_no} ------")
    query = """
        SELECT file_no, name, mobile_no, gender, birthday, insurance_company
        FROM patients
        WHERE file_no = ?
    """
    cursor.execute(query, (file_no,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        print("لم يتم العثور على مريض بهذا الرقم.")
        return

    print(f"رقم الملف       : {row[0]}")
    print(f"اسم المريض      : {row[1]}")
    print(f"رقم الجوال      : {row[2]}")
    print(f"الجنس           : {row[3]}")
    print(f"تاريخ الميلاد   : {row[4]}")
    print(f"شركة التأمين    : {row[5]}")


# 6) تقرير مطالبات مريض معيّن
def report_patient_claims_detail(file_no):
    conn = get_connection()
    cursor = conn.cursor()

    print(f"\n------ تقرير عن مطالبات المريض رقم ملفه: {file_no} ------")
    query = """
        SELECT claim_id, claim_date, amount, status
        FROM claims
        WHERE patient_file_no = ?
        ORDER BY claim_date
    """
    cursor.execute(query, (file_no,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("لا توجد مطالبات لهذا المريض.")
        return

    for row in rows:
        print(f"رقم المطالبة: {row[0]} | التاريخ: {row[1]} | المبلغ: {row[2]} | الحالة: {row[3]}")


# 7) تصدير المطالبات إلى CSV
def export_claims_csv(filename="claims_report.csv"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT claim_id, patient_file_no, claim_date, amount, status FROM claims")
    rows = cursor.fetchall()
    conn.close()

    with open(filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["رقم المطالبة", "ملف المريض", "تاريخ المطالبة", "المبلغ", "الحالة"])
        writer.writerows(rows)

    print(f"✅ تم تصدير تقرير المطالبات إلى {filename}")
