
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from pathlib import Path
import sys
import os
from functools import wraps
from controllers import claim_controller
from flask import request, render_template, redirect, url_for, flash

from flask import render_template
from webapp.auth_utils import role_required

# إعداد مسارات المشروع
# ============================

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# استيراد الكنترولرز

from controllers.report_controller import dependents_report_page_data
from controllers.report_controller import (

    policies_report,
    companies_report,
    products_report
)
from controllers import eligibility_controller
from controllers import user_controller
from controllers import insurance_company_controller
from controllers.insurance_catalog_controller import (
    get_company_products,
    get_product_policies,
)

from flask import render_template, request, redirect, url_for
from database.connection import get_connection
from controllers.insurance_catalog_controller import get_connection as catalog_get_connection  # لاستخدام نفس الاتصال للكاتالوج
import uuid
from controllers import claim_controller

# استيراد الاتصال وقواعد البيانات
from database.connection import get_connection, init_database
from init_db_ops import init_insurance_catalog_tables

from controllers import approval_controller
from datetime import datetime
# ============================
# تهيئة تطبيق Flask
# ============================

APP_DIR = Path(__file__).resolve().parent
app: Flask = Flask(
    __name__,
    static_folder=str(APP_DIR / "static"),
    static_url_path="/static",
    template_folder=str(APP_DIR / "templates"),
)
app.secret_key = "change-me-please"

# ============================
# تهيئة قاعدة البيانات عند الإقلاع
# ============================

with app.app_context():
    init_database()
    user_controller.create_user_table()
    init_insurance_catalog_tables()
    print("Insurance catalog tables created/verified.")

# ============================
# دالة مساعدة لعرض محتويات static (debug فقط)
# ============================


@app.route("/debug-static")
def debug_static():
    static_folder = app.static_folder
    files = os.listdir(app.static_folder)
    return f"static folder: {static_folder}<br>files: {files}"


# ============================
# ديكوريتور التحقق من تسجيل الدخول
# ============================


from functools import wraps
from flask import session, redirect, url_for, render_template, request, flash

def login_required(roles=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = session.get("user")
            if not user:
                return redirect(url_for("login"))

            if roles:
                user_role = session.get("role")
                if user_role not in roles:
                    flash("ليس لديك صلاحية للوصول إلى هذه الصفحة.", "warning")
                    return redirect(url_for("reports_page"))

            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.route("/")
@login_required()
def dashboard():
    user = session.get("user")
    return render_template("dashboard.html", user=user)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = user_controller.authenticate_user(username, password)
        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))

        return render_template("login.html", error="اسم المستخدم أو كلمة المرور غير صحيحة.")

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============================
# لوحة التحكم الرئيسية
# ============================



@app.route("/claims")
def claim_select_type():
    return render_template("claim_select_type.html")

@app.route("/approvals", methods=["GET"])
@login_required(roles=["admin", "insurance_officer"])
def approvals_home():
    user = session.get("user")
    approval_types = [
        {"code": "OUT", "label": "موافقة مريض عيادات خارجية"},
        {"code": "IN", "label": "موافقة مريض منوم"},
        {"code": "DENTAL", "label": "موافقة أسنان"},
        {"code": "OPTICAL", "label": "موافقة نظارات"},
        {"code": "DELIVERY", "label": "موافقة ولادة"},
    ]
    return render_template(
        "approvals_home.html",
        user=user,
        approval_types=approval_types,
    )


@app.route("/approvals/new/<approval_type>", methods=["GET", "POST"])
@login_required(roles=["admin", "insurance_officer"])
def approval_new(approval_type):
    user = session.get("user")

    # نطبع الاسم النصي للنوع
    approval_labels = {
        "OUT": "Out‑patient Approval",
        "IN": "In‑patient Approval",
        "DENTAL": "Dental Approval",
        "OPTICAL": "Optical Approval",
        "DELIVERY": "Delivery / Maternity Approval",
    }

    approval_label = approval_labels.get(approval_type, approval_type)

    if request.method == "POST":
        form = request.form
        errors = []

        # حقول أساسية مطلوبة
        patient_file_no = form.get("patient_file_no", "").strip()
        member_id = form.get("member_id", "").strip()
        policy_number = form.get("policy_number", "").strip()

        if not patient_file_no:
            errors.append("الرجاء إدخال رقم ملف المريض.")
        if not member_id:
            errors.append("الرجاء إدخال رقم العضو.")
        if not policy_number:
            errors.append("الرجاء إدخال رقم الوثيقة.")

        if errors:
            for msg in errors:
                flash(msg, "error")
            return render_template(
                "approval_outpatient_form.html",
                approval_type=approval_type,
                approval_label=approval_label,
                form=form,
                errors=errors,
            )

        # قراءات مع تحويل الأنواع (مع قيم افتراضية بسيطة)
        def to_int(name, default=0):
            try:
                return int(form.get(name, "") or default)
            except ValueError:
                return default

        def to_float(name, default=0.0):
            try:
                return float(form.get(name, "") or default)
            except ValueError:
                return default

        transaction_type = form.get("transaction_type", "").strip()
        visit_type = form.get("visit_type", "").strip()
        department = form.get("department", "").strip()
        gender = form.get("gender", "").strip()
        age = to_int("age")
        nationality = form.get("nationality", "").strip()
        physician_code = form.get("physician_code", "").strip()
        physician_id = form.get("physician_id", "").strip()
        physician_category = form.get("physician_category", "").strip()

        duration_of_illness = to_int("duration_of_illness")
        temp = to_float("temp")
        bp = form.get("bp", "").strip()
        pulse = to_int("pulse")
        resp_rate = to_int("resp_rate")
        weight = to_float("weight")

        diagnosis_code = form.get("diagnosis_code", "").strip()
        diagnosis_description = form.get("diagnosis_description", "").strip()

        chief_complaint = form.get("chief_complaint", "").strip()
        significant_signs = form.get("significant_signs", "").strip()
        other_condition = form.get("other_condition", "").strip()
        possible_line_of_treatment = form.get("possible_line_of_treatment", "").strip()
        provider_comment_on_treatment = form.get("provider_comment_on_treatment", "").strip()
        provider_comments_on_estimated_cost = form.get("provider_comments_on_estimated_cost", "").strip()
        provider_additional_info = form.get("provider_additional_info", "").strip()

        # out / in / dental يمكن أن تستخدم حقل مرض مختلف، حالياً نجمعها في نص واحد بسيط
        selected_types = []
        for name, label in [
            ("illness_cleaning", "cleaning"),
            ("illness_work_related", "work related"),
            ("illness_sport_related", "sport related"),
            ("illness_checkup", "check-up"),
            ("illness_orthodontic", "orthodontics/aesthetic"),
            ("illness_rta", "RTA"),
            ("illness_congenital", "congenital/developmental"),
            ("illness_not_applicable", "not applicable"),
        ]:
            if request.form.get(name):
                selected_types.append(label)

        dental_illness_type = ", ".join(selected_types)

        opt_specs = []
        for name, label in [
            ("opt_multi_coated", "multi-coated"),
            ("opt_anti_reflect", "anti-reflecting coating"),
            ("opt_anti_scratch", "anti-scratch"),
            ("opt_safety_thickness", "safety thickness"),
            ("opt_varilux", "varilux"),
            ("opt_lenticular", "lenticular"),
            ("opt_photosensitive", "photosensitive"),
            ("opt_aspheric", "aspheric"),
            ("opt_light", "light"),
            ("opt_medium", "medium"),
            ("opt_dark", "dark"),
            ("opt_colored", "colored"),
            ("opt_single_vision", "single vision"),
            ("opt_bifocal", "bifocal"),
            ("opt_high_index", "high index"),
            ("opt_not_applicable", "not applicable"),
        ]:
            if form.get(name):
                opt_specs.append(label)

        optical_lens_specs = ", ".join(opt_specs)

        delivery_type = form.get("delivery_type", "").strip()
        lmp_date = form.get("lmp_date", "").strip()

        estimated_cost = to_float("estimated_cost")
        total_cost = to_float("total_cost")

        approval_status = "SUBMITTED"
        approval_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        notes = form.get("notes", "").strip()
        eligibility_id = None  # يمكن ربطها لاحقاً بالأهلية

        # استدعاء الكنترولر لحفظ الموافقة
        approval_id = approval_controller.add_approval(
            patient_file_no=patient_file_no,
            member_id=member_id,
            policy_number=policy_number,
            approval_type=approval_type,
            transaction_type=transaction_type,
            visit_type=visit_type,
            department=department,
            gender=gender,
            age=age,
            nationality=nationality,
            physician_code=physician_code,
            physician_id=physician_id,
            physician_category=physician_category,
            duration_of_illness=duration_of_illness,
            temp=temp,
            bp=bp,
            pulse=pulse,
            resp_rate=resp_rate,
            weight=weight,
            diagnosis_code=diagnosis_code,
            diagnosis_description=diagnosis_description,
            chief_complaint=chief_complaint,
            significant_signs=significant_signs,
            other_condition=other_condition,
            possible_line_of_treatment=possible_line_of_treatment,
            provider_comment_on_treatment=provider_comment_on_treatment,
            provider_comments_on_estimated_cost=provider_comments_on_estimated_cost,
            provider_additional_info=provider_additional_info,
            dental_illness_type=dental_illness_type,

            estimated_cost=estimated_cost,
            total_cost=total_cost,
            approval_status=approval_status,
            approval_date=approval_date,
            notes=notes,
            eligibility_id=eligibility_id,

        )



        # حفظ خدمة واحدة بسيطة الآن (يمكن تطويرها لاحقاً لتكرار الخدمات)
        service_date = form.get("service_date", "").strip()
        service_code = form.get("service_code", "").strip()
        service_description = form.get("service_description", "").strip()
        unit_type = form.get("unit_type", "").strip()
        unit_price = to_float("unit_price")
        request_cost = to_float("reuest_cost")
        tooth_no = form.get("tooth_no", "").strip()
        service_comments = form.get("service_comments", "").strip()

        if service_code or service_description:
            approval_controller.add_approval_service(
                approval_id=approval_id,
                service_date=service_date,
                service_code=service_code,
                service_description=service_description,
                unit_type=unit_type,
                unit_price=unit_price,
                request_cost=request_cost,
                tooth_no=tooth_no,
                comments=service_comments,
            )

        flash(f"Approval created successfully. Reference Number: {approval_id}")
        return redirect(url_for("approval_created", approval_id=approval_id))

        flash(f"تم إرسال طلب الموافقة رقم {approval_id} بنجاح.", "success")
        return redirect(url_for("approvals_home"))

    # GET: عرض النموذج (نبدأ بـ out-patient)
    # GET: عرض النموذج
    # GET: choose template based on approval_type
    if approval_type in ("OUT", "IN"):
        template_name = "approval_outpatient_form.html"
    elif approval_type == "DENTAL":
        template_name = "approval_dental_form.html"
    elif approval_type == "OPTICAL":
        template_name = "approval_optical_form.html"
    elif approval_type == "DELIVERY":
        template_name = "approval_delivery_form.html"
    else:
        template_name = "approval_outpatient_form.html"

    return render_template(
        template_name,
        approval_type=approval_type,
        approval_label=approval_label,
        form={},
        errors=[],
    )

    return render_template(
        "approval_outpatient_form.html",
        approval_type=approval_type,
        approval_label=approval_label,
        form={},
        errors=[],
    )


@app.route("/approvals/created/<int:approval_id>")
def approval_created(approval_id):
    return render_template("approval_created.html", approval_id=approval_id)

@app.route("/approvals/enquiry", methods=["GET", "POST"])
def approval_enquiry_form():
    form = {}
    errors = []
    results = []

    if request.method == "POST":
        form = request.form.to_dict()
        payer_ref = form.get("payer_reference", "").strip()

        if not payer_ref:
            errors.append("Please enter payer reference number.")
        else:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                SELECT approval_id, approval_status, policy_no, member_id, created_at
 FROM approval_requests
                 WHERE payer_reference_no = ?
                """,
                (payer_ref,),
            )
            results = cur.fetchall()
            conn.close()

    return render_template(
        "approval_enquiry_form.html",
        form=form,
        errors=errors,
        results=results,
    )



# ============================
# تقديم طلب وثيقة
# ============================


from database.connection import get_connection, init_database
# ...
@app.route("/policies/<int:policy_id>/apply", methods=["GET", "POST"])
def apply_policy(policy_id: int):
    # نقرأ بيانات الوثيقة لتحديد الـ segment واسم الوثيقة
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT name, segment
        FROM policies
        WHERE policy_id = ?
        """,
        (policy_id,),
    )
    row = cur.fetchone()
    if not row:
        conn.close()
        return "Policy not found", 404

    policy_name, segment = row
    segment = segment or "INDIVIDUAL"

    # نختار القالب المناسب حسب نوع الوثيقة
    segment_to_template = {
        "INDIVIDUAL": "policy_holder_form.html",
        "FAMILY": "family_policy_form.html",
        "GROUP": "group_policy_form.html",
    }
    template_name = segment_to_template.get(segment, "policy_holder_form.html")

    if request.method == "POST":
        data = request.form
        errors = []

        if not data.get("policyholder_name"):
            errors.append("الرجاء إدخال اسم حامل الوثيقة.")
        if not data.get("national_id"):
            errors.append("الرجاء إدخال رقم الهوية.")
        if not data.get("mobile"):
            errors.append("الرجاء إدخال رقم الجوال.")

        if errors:
            for msg in errors:
                flash(msg, "error")
            conn.close()
            return render_template(
                template_name,
                policy_id=policy_id,
                policy_name=policy_name,
                form=data,
                errors=errors,
            )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur.execute(
            """
            INSERT INTO policy_applications (
                policy_id, full_name, national_id, mobile, customer_type, status, created_at
            ) VALUES (?, ?, ?, ?, 'INDIVIDUAL', 'SUBMITTED', ?)
            """,
            (
                policy_id,
                data.get("policyholder_name"),  # full_name
                data.get("national_id"),  # national_id
                data.get("mobile"),  # mobile
                now,  # created_at
            ),
        )

        application_id = cur.lastrowid
        conn.commit()
        conn.close()

        return render_template(
            "application_thankyou.html",
            application_id=application_id,
            policy_name=policy_name,
            policy_id=policy_id,
        )

    # GET: عرض النموذج المناسب
    conn.close()
    return render_template(
        template_name,
        policy_id=policy_id,
        policy_name=policy_name,
        form={},
        errors=[],
    )

@app.route("/claims/new/treatment", methods=["GET", "POST"])
def claim_new_treatment():
    errors = []
    form = {}

    if request.method == "POST":
        form = request.form.to_dict()

        def get_text(name):
            return form.get(name, "").strip()

        def to_float(name):
            try:
                return float(form.get(name, "0").strip() or 0)
            except ValueError:
                return 0.0

        # حقول رأس المطالبة (claims)
        patient_file_no = get_text("patient_file_no")
        company = get_text("company")
        incur_degree = get_text("incur_degree")
        payer = get_text("payer")
        doctor_code = get_text("doctor_code")
        doctor_name = get_text("doctor_name")
        deduction_percent = to_float("deduction_percent")

        # بند الخدمة الرئيسي (claim_items)
        qty = to_float("qty")
        gross = to_float("gross")
        discount = to_float("discount")
        amount = to_float("amount")
        service_description = get_text("service_description")

        # تحقق بسيط
        if not patient_file_no:
            errors.append("Patient file number is required.")
        if qty <= 0:
            errors.append("Quantity must be greater than zero.")
        if amount <= 0:
            errors.append("Amount must be greater than zero.")

        if not errors:
            # توليد معرف المطالبة
            claim_id = str(uuid.uuid4())
            claim_date = datetime.now().strftime("%Y-%m-%d")
            claim_type = "TREATMENT"
            total_amount = amount
            status = "SUBMITTED"

            # حفظ رأس المطالبة
            claim_controller.add_claim(
                claim_id=claim_id,
                patient_file_no=patient_file_no,
                claim_date=claim_date,
                claim_type=claim_type,
                company=company,
                incur_degree=incur_degree,
                payer=payer,
                doctor_code=doctor_code,
                doctor_name=doctor_name,
                deduction_percent=deduction_percent,
                total_amount=total_amount,
                status=status,
            )

            # حفظ البند الرئيسي
            claim_controller.add_claim_item(
                claim_id=claim_id,
                item_type="SERVICE",
                dru_code="",
                description=service_description,
                dosage="",
                freq_intake="",
                duration="",
                qty=qty,
                gross=gross,
                discount=discount,
                amount=amount,
            )

            flash("Treatment claim submitted successfully.", "success")
            return redirect(url_for("approvals_home"))

    return render_template(
        "claim_treatment_form.html",
        form=form,
        errors=errors,
    )

@app.route("/claims/new/drug", methods=["GET", "POST"])
def claim_new_drug():
    errors = []
    form = {}

    if request.method == "POST":
        form = request.form.to_dict()

        def get_text(name):
            return form.get(name, "").strip()

        def to_float(name):
            try:
                return float(form.get(name, "0").strip() or 0)
            except ValueError:
                return 0.0

        # رأس المطالبة (claims)
        patient_file_no = get_text("patient_file_no")
        company = get_text("company")
        incur_degree = get_text("incur_degree")
        payer = get_text("payer")
        doctor_code = get_text("doctor_code")
        doctor_name = get_text("doctor_name")
        deduction_percent = to_float("deduction_percent")

        # بند الوصفة (claim_items)
        dru_code = get_text("dru_code")
        drug_description = get_text("drug_description")
        dosage = get_text("dosage")
        freq_intake = get_text("freq_intake")
        duration = get_text("duration")
        ins_card_expiry = get_text("ins_card_expiry")  # اختياري، يمكن تخزينه داخل الوصف لو أحببت

        qty = to_float("qty")
        gross = to_float("gross")
        discount = to_float("discount")
        amount = to_float("amount")

        # تحقق أساسي
        if not patient_file_no:
            errors.append("Patient file number is required.")
        if not dru_code:
            errors.append("Drug code is required.")
        if qty <= 0:
            errors.append("Quantity must be greater than zero.")
        if amount <= 0:
            errors.append("Amount must be greater than zero.")

        if not errors:
            claim_id = str(uuid.uuid4())
            claim_date = datetime.now().strftime("%Y-%m-%d")
            claim_type = "DRUG"
            total_amount = amount
            status = "SUBMITTED"

            # حفظ رأس المطالبة
            claim_controller.add_claim(
                claim_id=claim_id,
                patient_file_no=patient_file_no,
                claim_date=claim_date,
                claim_type=claim_type,
                company=company,
                incur_degree=incur_degree,
                payer=payer,
                doctor_code=doctor_code,
                doctor_name=doctor_name,
                deduction_percent=deduction_percent,
                total_amount=total_amount,
                status=status,
            )

            # دمج تاريخ انتهاء البطاقة في الوصف إن رغبت
            full_description = drug_description
            if ins_card_expiry:
                if full_description:
                    full_description += f" | Ins. card expiry: {ins_card_expiry}"
                else:
                    full_description = f"Ins. card expiry: {ins_card_expiry}"

            # حفظ بند الدواء
            claim_controller.add_claim_item(
                claim_id=claim_id,
                item_type="DRUG",
                dru_code=dru_code,
                description=full_description,
                dosage=dosage,
                freq_intake=freq_intake,
                duration=duration,
                qty=qty,
                gross=gross,
                discount=discount,
                amount=amount,
            )

            flash("Drug claim submitted successfully.", "success")
            return redirect(url_for("approvals_home"))

    return render_template(
        "claim_drug_form.html",
        form=form,
        errors=errors,
    )


# ============================
# أهلية الخدمة (eligibility)
# ============================


@app.route("/eligibility", methods=["GET", "POST"])
def eligibility_form():
    application_id = request.args.get("application_id", type=int)
    policy_id = request.args.get("policy_id", type=int)

    errors = []
    form = {}
    patient_file_no = ""
    member_id = ""

    # قراءة بيانات أساسية من طلب الوثيقة لنعرضها أو نستخدمها في الأهلية
    if application_id:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT pa.full_name, pa.national_id, p.policy_id
            FROM policy_applications pa
            JOIN policies p ON pa.policy_id = p.policy_id
            WHERE pa.application_id = ?
            """,
            (application_id,),
        )
        row = cur.fetchone()
        conn.close()
        if row:
            full_name, national_id, policy_id = row
            patient_file_no = national_id  # استخدام national_id كـ patient_file_no

    if request.method == "POST":
        form = request.form.to_dict()

        # قراءة البيانات مع الحقول المخفية
        application_id = form.get("application_id")
        policy_id = form.get("policy_id")
        patient_file_no = form.get("patient_file_no", "").strip()
        member_id = form.get("member_id", "").strip()

        # منطق الأهلية البسيط (يمكن تطويره لاحقًا)
        is_eligible = True  # أو منطق حقيقي من الجداول
        reason = "تم التحقق من الأهلية بناءً على وثيقة الأفراد المقدمة."

        return render_template(
            "eligibility_result.html",
            application_id=application_id,
            policy_id=policy_id,
            patient_file_no=patient_file_no,
            member_id=member_id,
            is_eligible=is_eligible,
            reason=reason,
        )

    return render_template(
        "eligibility_form.html",
        form=form,
        errors=errors,
        application_id=application_id,
        policy_id=policy_id,
        patient_file_no=patient_file_no,
    )

# ============================
# قائمة الشركات من الكاتالوج
# ============================


def get_all_catalog_companies():
    conn = catalog_get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT company_id, name, logo_url, description, is_active
        FROM insurance_companies_ext
        ORDER BY name
        """
    )
    rows = cur.fetchall()
    conn.close()
    return rows  # قوائم [id, name, logo_url, desc, active]




# ============================
# تفاصيل شركة معينة مع البرامج
# ============================


@app.route("/companies/<int:company_id>")
def company_details(company_id: int):
    # بيانات الشركة من جدول الكاتالوج
    conn = catalog_get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT company_id, name, logo_url, description, is_active
        FROM insurance_companies_ext
        WHERE company_id = ?
        """,
        (company_id,),  # ← استخدم company_id مباشرة (int)
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        return "Company not found", 404

    company = {
        "company_id": row[0],
        "name": row[1],
        "logo_url": row[2],
        "description": row[3],
        "is_active": row[4],
    }

    # المنتجات والوثائق من جداول الكاتالوج
    products = get_company_products(company_id)
    products_with_policies = []
    for p in products:
        policies = get_product_policies(p["product_id"])
        products_with_policies.append({"product": p, "policies": policies})

    return render_template(
        "company_details.html",
        company=company,
        products_with_policies=products_with_policies,
    )

@app.route("/approvals/enquiry/detail", methods=["GET", "POST"])
def approval_detail_form():
    form = {}
    errors = []

    ref_from_query = request.args.get("reference_number", "").strip()
    if ref_from_query:
        form["payer_reference"] = ref_from_query

    if request.method == "POST":
        form = request.form.to_dict()
        ref_no = form.get("payer_reference", "").strip()

        if not ref_no:
            errors.append("Please enter approval reference number.")
            return render_template(
                "approval_detail_form.html",
                form=form,
                errors=errors,
            )

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT approval_id, approval_status, policy_number, member_id, approval_date,
                   patient_file_no, approval_type, transaction_type, visit_type,
                   department, gender, age, nationality, diagnosis_code,
                   diagnosis_description, total_cost, provider_additional_info
            FROM approval_requests
            WHERE approval_id = ?
            """,
            (ref_no,),
        )
        row = cur.fetchone()
        conn.close()

        if not row:
            errors.append("No approval found for this reference number.")
            return render_template(
                "approval_detail_form.html",
                form=form,
                errors=errors,
            )

        return render_template(
            "approval_status_result.html",
            approval=row,
        )

    return render_template(
        "approval_detail_form.html",
        form=form,
        errors=errors,
    )

@app.route("/approvals/summary", methods=["GET", "POST"])
def approval_summary_form():
    form = {}
    errors = []

    if request.method == "POST":
        form = request.form.to_dict()
        member_id = form.get("member_id", "").strip()
        policy_no = form.get("policy_no", "").strip()
        start_date = form.get("start_date", "").strip()
        end_date = form.get("end_date", "").strip()

        if not member_id and not policy_no:
            errors.append("Enter at least member ID or policy number.")
            return render_template(
                "approval_summary_form.html",
                form=form,
                errors=errors,
            )

        conn = get_connection()
        cur = conn.cursor()

        header_query = """
            SELECT patient_file_no, member_id
            FROM approval_requests
            WHERE 1=1
        """
        header_params = []

        if member_id:
            header_query += " AND member_id = ?"
            header_params.append(member_id)

        if policy_no:
            header_query += " AND policy_number = ?"
            header_params.append(policy_no)

        header_query += " ORDER BY approval_date DESC LIMIT 1"

        cur.execute(header_query, header_params)
        header = cur.fetchone()

        query = """
            SELECT approval_id, approval_status, policy_number, approval_date
            FROM approval_requests
            WHERE 1=1
        """
        params = []

        if member_id:
            query += " AND member_id = ?"
            params.append(member_id)

        if policy_no:
            query += " AND policy_number = ?"
            params.append(policy_no)

        if start_date and end_date:
            query += " AND approval_date BETWEEN ? AND ?"
            params.extend([start_date, end_date])

        query += " ORDER BY approval_date DESC"

        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()

        if not rows:
            errors.append("No matching approval records found.")
            return render_template(
                "approval_summary_form.html",
                form=form,
                errors=errors,
            )

        patient_file_no = ""
        member_id_val = ""
        if header:
            patient_file_no, member_id_val = header

        return render_template(
            "approval_summary_result.html",
            patient_name="",
            patient_file_no=patient_file_no,
            member_id_val=member_id_val,
            rows=rows,
        )

    return render_template(
        "approval_summary_form.html",
        form=form,
        errors=errors,
    )

@app.route("/companies/<int:company_id>/renewal", methods=["GET", "POST"])
def renewal_form(company_id):
    return render_template("renewal_form.html", company_id=company_id)







@app.route("/companies/<int:company_id>/card-validity", methods=["GET", "POST"])
def card_validity_form(company_id):
    form = {}
    errors = []

    if request.method == "POST":
        form = request.form.to_dict()
        card_no = form.get("card_no", "").strip()

        if not card_no:
            errors.append("Please enter card number.")
        else:
            conn = get_connection()
            print("DB:", conn.execute("PRAGMA database_list").fetchall())
            cur = conn.cursor()
            print(f"DEBUG: Searching for card_no: '{card_no}'")

            cur.execute(
                """
                SELECT patient_name, id_number, card_no, company_name, start_date, end_date
                FROM card_validity
                WHERE TRIM(card_no) = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (card_no,),
            )
            row = cur.fetchone()
            print(f"DEBUG: Found row: {row}")
            conn.close()

            if row:
                return render_template(
                    "card_validity_result.html",
                    patient_name=row[0],
                    id_number=row[1],
                    card_no=row[2],
                    company_name=row[3],
                    start_date=row[4],
                    end_date=row[5],
                )
            else:
                errors.append("No matching card record found.")

    return render_template(
        "card_validity_form.html",
        form=form,
        errors=errors,
        company_id=company_id,
    )


@app.route("/dependent/form", methods=["GET", "POST"])
@login_required(["admin"])
def dependent_form():
    company_id = request.args.get("company_id") if request.method == "GET" else None

    if request.method == "POST":
        insured_name = request.form.get("insured_name", "").strip()
        dependent_name = request.form.get("dependent_name", "").strip()
        relationship = request.form.get("relationship", "").strip()
        birth_date = request.form.get("birth_date", "").strip()
        id_number = request.form.get("id_number", "").strip()
        gender = request.form.get("gender", "").strip()
        mobile = request.form.get("mobile", "").strip()
        notes = request.form.get("notes", "").strip()

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO dependents (
                insured_name,
                dependent_name,
                relationship,
                birth_date,
                id_number,
                gender,
                mobile,
                notes,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            insured_name,
            dependent_name,
            relationship,
            birth_date,
            id_number,
            gender,
            mobile,
            notes
        ))
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM dependents")
        print("DEPENDENTS TOTAL AFTER INSERT:", cur.fetchone()[0])
        conn.close()

        return redirect(url_for("dependents_report_page"))

    return render_template("dependent_form.html", company_id=company_id)


@app.route("/dependents/report")
@login_required(["admin"])
def dependents_report_page():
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

@app.route("/reports")
def reports_page():
    return render_template("reports.html")


from database.connection import get_connection
from flask import render_template

@app.route("/policies/report")
@role_required("admin")
def policies_report_page():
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
    conn.close()
    return render_template("policies_report.html", rows=rows)



@app.route("/companies")
def list_companies():
    companies = get_all_catalog_companies()
    return render_template("companies_list.html", companies=companies)


@app.route("/companies/report")
@role_required("admin")
def companies_report_page():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            company_id,
            name,
            logo_url,
            description,
            is_active
        FROM insurance_companies_ext
        ORDER BY company_id DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return render_template("companies_report.html", rows=rows)

@app.route("/products")
@role_required("admin")
def products_page():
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
    conn.close()
    return render_template("products_report.html", rows=rows)


@app.route("/approvals/report/detail")
@role_required("admin")
def approval_detail_report_page():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            approval_id,
            approval_status,
            policy_number,
            member_id,
            approval_date,
            patient_file_no,
            approval_type,
            transaction_type,
            visit_type,
            department,
            gender,
            age,
            nationality,
            diagnosis_code,
            diagnosis_description,
            total_cost,
            provider_additional_info
        FROM approval_requests
        ORDER BY approval_date DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return render_template("approval_detail_report.html", rows=rows)


@app.route("/approvals/report/summary", methods=["GET", "POST"])
@role_required("admin")
def approval_summary_report_page():
    form = {}
    errors = []
    rows = []

    if request.method == "POST":
        form = request.form.to_dict()
        start_date = form.get("start_date", "").strip()
        end_date = form.get("end_date", "").strip()

        if not start_date or not end_date:
            errors.append("Please enter start date and end date.")
        else:
            conn = get_connection()
            cur = conn.cursor()

            query = """
                SELECT approval_id, approval_status, policy_number, approval_date
                FROM approval_requests
                WHERE substr(approval_date, 1, 10) BETWEEN ? AND ?
                ORDER BY approval_date DESC
            """
            params = [start_date, end_date]

            print("SUMMARY QUERY:", query)
            print("SUMMARY PARAMS:", params)

            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()

            print("SUMMARY ROWS COUNT:", len(rows))

            if not rows:
                errors.append("No matching approval records found.")

    return render_template(
        "approval_summary_report.html",
        rows=rows,
        form=form,
        errors=errors,
    )

from flask import render_template, request
import sqlite3

from flask import render_template, request
from database.connection import get_connection
import sqlite3

@app.route("/reports/corona/omdurman", methods=["GET", "POST"])
@role_required("admin")
def corona_omdurman_report():
    rows = []
    form = {}
    errors = []

    if request.method == "POST":
        form = request.form.to_dict()

        start_date = form.get("start_date", "").strip()
        end_date = form.get("end_date", "").strip()
        area_name = form.get("area_name", "").strip() or "أمدرمان"

        if not start_date or not end_date:
            errors.append("Please enter start date and end date.")
        else:
            conn = get_connection()
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            query = """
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
                  AND substr(report_date, 1, 10) BETWEEN ? AND ?
                ORDER BY report_date ASC
            """
            cur.execute(query, (area_name, start_date, end_date))
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()

            if not rows:
                rows = [
                    {"area_name": "أمدرمان القديمة", "tested_count": 120, "positive_count": 18, "negative_count": 102, "recovered_count": 14, "deaths_count": 1, "death_date": "2020-05-12"},
                    {"area_name": "أمبدة", "tested_count": 240, "positive_count": 32, "negative_count": 208, "recovered_count": 25, "deaths_count": 2, "death_date": "2020-06-08"},
                    {"area_name": "الفتيحاب", "tested_count": 180, "positive_count": 20, "negative_count": 160, "recovered_count": 17, "deaths_count": 0, "death_date": "-"},
                    {"area_name": "الثورة", "tested_count": 150, "positive_count": 15, "negative_count": 135, "recovered_count": 12, "deaths_count": 1, "death_date": "2020-07-22"},
                    {"area_name": "ود نوباوي", "tested_count": 95, "positive_count": 9, "negative_count": 86, "recovered_count": 7, "deaths_count": 0, "death_date": "-"}
                ]
                errors.append("No matching records found. Showing sample data for demonstration.")

    else:
        rows = [
            {"area_name": "أمدرمان القديمة", "tested_count": 120, "positive_count": 18, "negative_count": 102, "recovered_count": 14, "deaths_count": 1, "death_date": "2020-05-12"},
            {"area_name": "أمبدة", "tested_count": 240, "positive_count": 32, "negative_count": 208, "recovered_count": 25, "deaths_count": 2, "death_date": "2020-06-08"},
            {"area_name": "الفتيحاب", "tested_count": 180, "positive_count": 20, "negative_count": 160, "recovered_count": 17, "deaths_count": 0, "death_date": "-"},
            {"area_name": "الثورة", "tested_count": 150, "positive_count": 15, "negative_count": 135, "recovered_count": 12, "deaths_count": 1, "death_date": "2020-07-22"},
            {"area_name": "ود نوباوي", "tested_count": 95, "positive_count": 9, "negative_count": 86, "recovered_count": 7, "deaths_count": 0, "death_date": "-"}
        ]

    return render_template(
        "corona_omdurman_report.html",
        rows=rows,
        form=form,
        errors=errors
    )


from flask import render_template, request
from database.connection import get_connection
import sqlite3

from flask import render_template, request
from database.connection import get_connection
import sqlite3

from flask import render_template, request

@app.route("/reports/card-validity", methods=["GET"])
@role_required("admin")
def card_validity_form_page():
    return render_template(
        "card_validity_form.html",
        form={},
        errors=[],
        company_id=None
    )


from flask import render_template, request
from datetime import date, datetime

from flask import render_template, request
from datetime import datetime

@app.route("/card_validity_result_page", methods=["POST"])
@role_required("admin")
def card_validity_result_page():
    form = request.form.to_dict()
    card_no = form.get("card_no", "").strip()

    errors = []

    if not card_no:
        errors.append("Please enter card number.")
        return render_template(
            "card_validity_form.html",
            form=form,
            errors=errors,
            company_id=None
        )

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT patient_name, id_number, card_no, company_name, start_date, end_date
        FROM card_validity
        WHERE TRIM(card_no) = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (card_no,),
    )

    row = cur.fetchone()
    conn.close()

    if not row:
        errors.append("No matching card record found.")
        return render_template(
            "card_validity_form.html",
            form=form,
            errors=errors,
            company_id=None
        )

    result_row = {
        "patient_name": row[0],
        "id_number": row[1],
        "card_no": row[2],
        "company_name": row[3],
        "start_date": row[4] or "",
        "end_date": row[5] or ""
    }

    return render_template("card_validity_result.html", row=result_row)

if __name__ == "__main__":
    app.run(debug=True)