from flask import render_template, request, redirect, url_for
from database.connection import get_connection

def dependent_form(company_id):
    if request.method == "POST":
        insured_name = request.form.get("insured_name", "").strip()
        dependent_name = request.form.get("dependent_name", "").strip()
        relationship = request.form.get("relationship", "").strip()
        birth_date = request.form.get("birth_date", "").strip()
        id_number = request.form.get("id_number", "").strip()
        gender = request.form.get("gender", "").strip()
        mobile = request.form.get("mobile", "").strip()
        notes = request.form.get("notes", "").strip()

        errors = []
        if not insured_name:
            errors.append("يرجى إدخال اسم المؤمن له.")
        if not dependent_name:
            errors.append("يرجى إدخال اسم المعال.")

        if errors:
            return render_template(
                "dependent_form.html",
                company_id=company_id,
                errors=errors,
                form=request.form
            )

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO dependents
            (insured_name, dependent_name, relationship, birth_date, id_number, gender, mobile, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            insured_name, dependent_name, relationship, birth_date,
            id_number, gender, mobile, notes
        ))
        conn.commit()
        conn.close()

        return redirect(url_for("dependents_report", company_id=company_id))

    return render_template("dependent_form.html", company_id=company_id, form={})


from flask import render_template, request, redirect, url_for
from database.connection import get_connection


def save_dependent():
    if request.method == "POST":
        insured_name = request.form.get("insured_name", "").strip()
        dependent_name = request.form.get("dependent_name", "").strip()
        relationship = request.form.get("relationship", "").strip()
        birth_date = request.form.get("birth_date", "").strip()
        id_number = request.form.get("id_number", "").strip()
        gender = request.form.get("gender", "").strip()
        mobile = request.form.get("mobile", "").strip()
        notes = request.form.get("notes", "").strip()

        errors = []
        if not insured_name:
            errors.append("اسم المؤمن له مطلوب.")
        if not dependent_name:
            errors.append("اسم المعال مطلوب.")

        if errors:
            return render_template(
                "dependent_form.html",
                errors=errors,
                form=request.form
            )

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO dependents (
                insured_name, dependent_name, relationship,
                birth_date, id_number, gender, mobile, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            insured_name, dependent_name, relationship,
            birth_date, id_number, gender, mobile, notes
        ))
        conn.commit()
        conn.close()

        return redirect(url_for("dependents_report"))

    return render_template("dependent_form.html", errors=[], form={})