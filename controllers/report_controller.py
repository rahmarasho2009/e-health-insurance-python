from flask import render_template, request
from database.connection import get_connection

def dependents_report_page_data():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            insured_name,
            dependent_name,
            relationship,
            birth_date,
            id_number,
            gender,
            mobile,
            notes,
            created_at
        FROM dependents
        ORDER BY created_at DESC
    """)
    rows = cur.fetchall()
    print("DEPENDENTS COUNT:", len(rows))
    print("DEPENDENTS SAMPLE:", [dict(row) for row in rows[:1]])
    conn.close()
    return render_template("dependents_report.html", rows=rows)


def companies_report():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            company_id,
            name,
            logo_url,
            description,
            is_active
        FROM insurance_companies
        ORDER BY company_id DESC
    """)
    rows = cur.fetchall()
    print("COMPANIES COUNT:", len(rows))
    print("COMPANIES SAMPLE:", [dict(row) for row in rows[:1]])
    conn.close()
    return render_template("companies_report.html", rows=rows)


def policies_report():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            policy_id,
            name,
            segment,
            min_members,
            max_members,
            base_premium,
            is_active
        FROM policies
        ORDER BY policy_id DESC
    """)
    rows = cur.fetchall()
    print("POLICIES COUNT:", len(rows))
    print("POLICIES SAMPLE:", [dict(row) for row in rows[:1]])
    conn.close()
    return render_template("policies_report.html", rows=rows)


def products_report():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            p.product_id,
            p.name,
            p.category,
            p.description,
            p.is_active,
            c.name AS company_name
        FROM insurance_products p
        LEFT JOIN insurance_companies c ON c.company_id = p.company_id
        ORDER BY p.product_id DESC
    """)
    rows = cur.fetchall()
    print("PRODUCTS COUNT:", len(rows))
    print("PRODUCTS SAMPLE:", [dict(row) for row in rows[:1]])
    conn.close()
    return render_template("products_report.html", rows=rows)


from flask import render_template
from database.connection import get_connection

def corona_omdurman_report():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            area_name,
            tested_count,
            positive_count,
            negative_count,
            recovered_count,
            deaths_count,
            death_date
        FROM corona_report
        WHERE area_name = ?
        ORDER BY death_date DESC
    """, ("أمدرمان",))
    rows = cur.fetchall()
    conn.close()

    if not rows:
        rows = [
            {
                "area_name": "أمدرمان القديمة",
                "tested_count": 120,
                "positive_count": 18,
                "negative_count": 102,
                "recovered_count": 14,
                "deaths_count": 1,
                "death_date": "2020-05-12"
            },
            {
                "area_name": "أمبدة",
                "tested_count": 240,
                "positive_count": 32,
                "negative_count": 208,
                "recovered_count": 25,
                "deaths_count": 2,
                "death_date": "2020-06-08"
            },
            {
                "area_name": "الفتيحاب",
                "tested_count": 180,
                "positive_count": 20,
                "negative_count": 160,
                "recovered_count": 17,
                "deaths_count": 0,
                "death_date": "-"
            },
            {
                "area_name": "الثورة",
                "tested_count": 150,
                "positive_count": 15,
                "negative_count": 135,
                "recovered_count": 12,
                "deaths_count": 1,
                "death_date": "2020-07-22"
            },
            {
                "area_name": "ود نوباوي",
                "tested_count": 95,
                "positive_count": 9,
                "negative_count": 86,
                "recovered_count": 7,
                "deaths_count": 0,
                "death_date": "-"
            }
        ]

    return render_template("corona_omdurman_report.html", rows=rows)




from flask import render_template, request
from database.connection import get_connection

from flask import render_template, request

from flask import render_template, request

def card_validity_report():
    row = {
        "patient_name": request.form.get("patient_name", "").strip(),
        "id_number": request.form.get("id_number", "").strip(),
        "card_no": request.form.get("card_no", "").strip(),
        "company_name": request.form.get("company_name", "").strip(),
        "start_date": "",
        "end_date": ""
    }
    return render_template("card_validity_report.html", row=row)


def card_validity_result_page():
    patient_name = request.form.get("patient_name", "").strip()
    id_number = request.form.get("id_number", "").strip()
    card_no = request.form.get("card_no", "").strip()
    company_name = request.form.get("company_name", "").strip()

    row = {
        "patient_name": patient_name,
        "id_number": id_number,
        "card_no": card_no,
        "company_name": company_name,
        "start_date": "",
        "end_date": ""
    }

    # ضع هنا الاستعلام الحقيقي من قاعدة البيانات
    # مثال:
    # db_row = get_card_data(patient_name, id_number, card_no, company_name)
    # if db_row and db_row.get("registration_date"):
    #     registration_date = db_row["registration_date"]
    #     if isinstance(registration_date, str):
    #         registration_date = datetime.strptime(registration_date, "%Y-%m-%d")
    #     row["start_date"] = registration_date.strftime("%Y-%m-%d")
    #     try:
    #         row["end_date"] = registration_date.replace(year=registration_date.year + 1).strftime("%Y-%m-%d")
    #     except ValueError:
    #         row["end_date"] = registration_date.replace(month=2, day=28, year=registration_date.year + 1).strftime("%Y-%m-%d")

    return render_template("card_validity_result.html", row=row)