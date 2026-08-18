import sys

from controllers.insurance_catalog_controller import (
    create_insurance_catalog_tables,
    get_connection,
    seed_sample_policies_for_product,
)

from controllers.user_controller import (
    create_user_table,
    add_user,
    authenticate_user,
    get_all_users,
)

# باقي الاستيرادات كما هي...


from controllers.patient_controller import (
    create_patients_table,
    add_patient,
    get_all_patients,
    update_patient,
    delete_patient,
    search_patients_by_name,
)

from controllers.doctor_controller import (
    create_doctors_table,
    add_doctor,
    get_all_doctors,
    update_doctor,
    delete_doctor,
    search_doctors_by_name,
)

from controllers.claim_controller import (
    init_claims_schema,
    add_claim,
    get_all_claims,
    search_claims_by_id,
    search_claims_by_status,
    add_claim_item,
)

from controllers.insurance_company_controller import (
    create_insurance_companies_table,
    add_insurance_company,
    get_all_insurance_companies,
)

from controllers.eligibility_controller import (
    create_eligibility_table,
    add_eligibility_request,
    get_eligibility_by_member,
)

from controllers.approval_controller import (
    create_approval_table,
    add_approval,
    get_all_approvals,
    get_approvals_by_patient,
    create_approval_services_table,
    add_approval_service,
    get_services_by_approval,
)

from reports import report_maker
from reports import insurance_reports

from models.patient import Patient
from models.doctor import Doctor


# =========================
# تسجيل الدخول
# =========================

def login_menu():
    print("=== تسجيل الدخول للنظام ===")
    username = input("اسم المستخدم: ").strip()
    password = input("كلمة المرور: ").strip()
    user_result = authenticate_user(username, password)
    if user_result:
        print(f"مرحباً {user_result['username']} - دورك: {user_result['role']}")
        return user_result
    else:
        print("❌ بيانات الدخول غير صحيحة! حاول مجدداً.")
        return None


# =========================
# إدارة المرضى
# =========================

def patient_menu():
    while True:
        print("\n-- إدارة المرضى --")
        print("1. إضافة مريض")
        print("2. عرض جميع المرضى")
        print("3. تعديل بيانات مريض")
        print("4. حذف مريض")
        print("5. بحث عن مريض بالاسم")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            file_no = input("رقم الملف: ").strip()
            name = input("اسم المريض: ").strip()
            mobile = input("الجوال: ").strip()
            gender = input("الجنس: ").strip()
            birthday = input("تاريخ الميلاد (yyyy-mm-dd): ").strip()
            company = input("شركة التأمين: ").strip()
            p = Patient(file_no, name, mobile, gender, birthday, company)
            add_patient(p)
            print("✅ تم إضافة المريض.")
        elif sub == "2":
            patients = get_all_patients()
            if not patients:
                print("لا يوجد مرضى مسجلون.")
            else:
                for p in patients:
                    print(p.file_no, p.name, p.mobile_no, p.insurance_company)
        elif sub == "3":
            file_no = input("أدخل رقم ملف المريض المراد تعديله: ").strip()
            old_patient = next(
                (x for x in get_all_patients() if x.file_no == file_no),
                None,
            )
            if not old_patient:
                print("❌ رقم ملف غير صحيح!")
                continue
            print("أدخل البيانات الجديدة (اتركه فارغًا ليبقى كما هو):")
            name = (
                input(f"اسم المريض [{old_patient.name}]: ").strip()
                or old_patient.name
            )
            mobile = (
                input(f"الجوال [{old_patient.mobile_no}]: ").strip()
                or old_patient.mobile_no
            )
            gender = (
                input(f"الجنس [{old_patient.gender}]: ").strip()
                or old_patient.gender
            )
            birthday = (
                input(f"تاريخ الميلاد [{old_patient.birthday}]: ").strip()
                or old_patient.birthday
            )
            company = (
                input(
                    f"شركة التأمين [{old_patient.insurance_company}]: "
                ).strip()
                or old_patient.insurance_company
            )
            update_patient(file_no, name, mobile, gender, birthday, company)
            print("✅ تم التعديل بنجاح.")
        elif sub == "4":
            file_no = input("أدخل رقم ملف المريض المطلوب حذفه: ").strip()
            confirm = input(
                "هل أنت متأكد أنك تريد الحذف؟ (نعم/لا): "
            ).strip()
            if confirm.lower() == "نعم":
                delete_patient(file_no)
                print("✅ تم الحذف بنجاح.")
            else:
                print("تم إلغاء العملية.")
        elif sub == "5":
            keyword = input("ادخل اسم أو جزء من اسم المريض: ").strip()
            results = search_patients_by_name(keyword)
            if results:
                for p in results:
                    print(
                        p.file_no,
                        p.name,
                        p.mobile_no,
                        p.insurance_company,
                    )
            else:
                print("❌ لا يوجد نتائج مطابقة.")
        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")


# =========================
# إدارة الأطباء
# =========================

def doctor_menu():
    while True:
        print("\n-- إدارة الأطباء --")
        print("1. إضافة طبيب")
        print("2. عرض كل الأطباء")
        print("3. تعديل طبيب")
        print("4. حذف طبيب")
        print("5. بحث عن طبيب بالاسم")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            doctor_id = input("رقم الطبيب: ").strip()
            name = input("اسم الطبيب: ").strip()
            specialty = input("التخصص: ").strip()
            phone = input("الجوال: ").strip()
            d = Doctor(doctor_id, name, specialty, phone)
            add_doctor(d)
            print("✅ تم إضافة الطبيب.")
        elif sub == "2":
            doctors = get_all_doctors()
            if not doctors:
                print("لا يوجد أطباء مسجلون.")
            else:
                for d in doctors:
                    print(d.doctor_id, d.name, d.specialty, d.phone)
        elif sub == "3":
            doctor_id = input(
                "أدخل رقم الطبيب المطلوب تعديله: "
            ).strip()
            old_doctor = next(
                (x for x in get_all_doctors() if x.doctor_id == doctor_id),
                None,
            )
            if not old_doctor:
                print("❌ رقم طبيب غير صحيح!")
                continue
            name = (
                input(f"اسم الطبيب [{old_doctor.name}]: ").strip()
                or old_doctor.name
            )
            specialty = (
                input(
                    f"التخصص [{old_doctor.specialty}]: "
                ).strip()
                or old_doctor.specialty
            )
            phone = (
                input(f"الجوال [{old_doctor.phone}]: ").strip()
                or old_doctor.phone
            )
            update_doctor(doctor_id, name, specialty, phone)
            print("✅ تم التعديل بنجاح.")
        elif sub == "4":
            doctor_id = input(
                "أدخل رقم الطبيب المطلوب حذفه: "
            ).strip()
            confirm = input(
                "هل أنت متأكد أنك تريد الحذف؟ (نعم/لا): "
            ).strip()
            if confirm.lower() == "نعم":
                delete_doctor(doctor_id)
                print("✅ تم الحذف بنجاح.")
            else:
                print("تم إلغاء العملية.")
        elif sub == "5":
            keyword = input(
                "ادخل اسم أو جزء من اسم الطبيب: "
            ).strip()
            results = search_doctors_by_name(keyword)
            if results:
                for d in results:
                    print(d.doctor_id, d.name, d.specialty, d.phone)
            else:
                print("❌ لا يوجد نتائج.")
        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")


# =========================
# إدارة شركات التأمين
# =========================

def insurance_menu():
    while True:
        print("\n-- إدارة الشركات --")
        print("1. إضافة شركة")
        print("2. عرض كل الشركات")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            name = input("اسم الشركة: ").strip()
            products = input("المنتجات (مفصولة بفاصلة): ").strip()
            policies = input("اسماء الوثائق (مفصولة بفاصلة): ").strip()

            # نخزن المنتجات والوثائق كتوضيح في حقل الوصف
            description = f"المنتجات: {products} | الوثائق: {policies}"
            logo_url = None
            is_active = 1

            add_insurance_company(
                name=name,
                logo_url=logo_url,
                description=description,
                is_active=is_active,
            )
            print("✅ تم إضافة الشركة.")

        elif sub == "2":
            companies = get_all_insurance_companies()
            if not companies:
                print("لا توجد شركات مسجلة.")
            else:
                for c in companies:
                    print(
                        f"{c['company_id']} | {c['name']} | {c['description']} | فعال: {c['is_active']}"
                    )

        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")

# =========================
# إدارة المطالبات
# =========================

# =========================
# إدارة المطالبات (claims)
# =========================
# =========================
# إدارة المطالبات (claims)
# =========================

def claim_menu():
    while True:
        print("\n-- إدارة المطالبات --")
        print("1. إضافة مطالبة (علاج / دواء)")
        print("2. عرض كل المطالبات")
        print("3. بحث عن مطالبة برقم المطالبة")
        print("4. بحث عن مطالبة بالحالة")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            claim_id = input("رقم المطالبة: ").strip()
            patient_file_no = input("رقم ملف المريض: ").strip()
            claim_date = input("تاريخ المطالبة (yyyy-mm-dd): ").strip()
            claim_type = input("نوع المطالبة (TREATMENT/DRUG): ").strip().upper()
            if claim_type not in ("TREATMENT", "DRUG"):
                print("❌ نوع مطالبة غير صحيح، سيتم اعتباره TREATMENT.")
                claim_type = "TREATMENT"

            company = input("شركة التأمين (اختياري): ").strip()
            incur_degree = input("Incur-degree (اختياري): ").strip()
            payer = input("Payer / الشركة الوسيطة: ").strip()
            doctor_code = input("Doctor code: ").strip()
            doctor_name = input("Doctor name: ").strip()
            deduction_percent = float(
                input("Deduction % (اكتب 0 إن لم يوجد): ").strip() or 0
            )

            print("\n--- بند المطالبة الرئيسي (خدمة / دواء) ---")
            item_type = "DRUG" if claim_type == "DRUG" else "SERVICE"
            dru_code = input("Dru/Service code: ").strip()
            description = input("الوصف: ").strip()
            dosage = input("Dosage (إن وجد): ").strip()
            freq_intake = input("Freq/Intake (إن وجد): ").strip()
            duration = input("Duration (إن وجد): ").strip()
            qty = float(input("Qty: ").strip() or 1)
            gross = float(input("Gross: ").strip() or 0)
            discount = float(input("Discount: ").strip() or 0)
            amount = float(input("Amount (الصافي): ").strip() or 0)

            total_amount = amount  # حالياً = بند واحد

            add_claim(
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
                status="NEW",
            )

            add_claim_item(
                claim_id=claim_id,
                item_type=item_type,
                dru_code=dru_code,
                description=description,
                dosage=dosage,
                freq_intake=freq_intake,
                duration=duration,
                qty=qty,
                gross=gross,
                discount=discount,
                amount=amount,
            )

            print("✅ تم إضافة المطالبة مع بند واحد.")

        elif sub == "2":
            claims = get_all_claims()
            if not claims:
                print("لا توجد مطالبات.")
            else:
                for c in claims:
                    print(
                        c["claim_id"],
                        c["patient_file_no"],
                        c["claim_date"],
                        c["claim_type"],
                        c["total_amount"],
                        c["status"],
                    )

        elif sub == "3":
            cid = input("ادخل رقم المطالبة أو جزء منه: ").strip()
            results = search_claims_by_id(cid)
            if results:
                for c in results:
                    print(
                        c["claim_id"],
                        c["patient_file_no"],
                        c["claim_date"],
                        c["claim_type"],
                        c["total_amount"],
                        c["status"],
                    )
            else:
                print("❌ لا يوجد مطالبة بهذا الرقم.")

        elif sub == "4":
            st = input("ادخل نص أو جزء من نص الحالة: ").strip()
            results = search_claims_by_status(st)
            if results:
                for c in results:
                    print(
                        c["claim_id"],
                        c["patient_file_no"],
                        c["claim_date"],
                        c["claim_type"],
                        c["total_amount"],
                        c["status"],
                    )
            else:
                print("❌ لا يوجد مطالبات بهذا البحث.")

        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")

# =========================
# إدارة المستخدمين
# =========================

def users_menu():
    while True:
        print("\n-- إدارة المستخدمين (مسؤول النظام) --")
        print("1. إضافة مستخدم")
        print("2. عرض جميع المستخدمين")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            user_id = input("User ID: ").strip()
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            role = input("Role (admin/insurance_officer/user): ").strip()
            email = input("Email: ").strip()
            add_user(user_id, username, password, role, email)
            print("✅ تم إضافة المستخدم.")
        elif sub == "2":
            users = get_all_users()
            if not users:
                print("لا يوجد مستخدمون.")
            else:
                for u in users:
                    print(u)
        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")


# =========================
# إدارة أهلية العضوية
# =========================

def eligibility_menu():
    while True:
        print("\n-- إدارة أهلية العضوية --")
        print("1. إضافة طلب تأكيد عضوية")
        print("2. عرض طلبات عضو معيّن")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub == "1":
            member_id = input("Member ID: ").strip()
            policy_number = input("Policy Number: ").strip()
            payer = input("Payer / TPA: ").strip()
            visit_date = input("Visit date (yyyy-mm-dd): ").strip()
            visit_time = input("Visit time (HH:MM:SS): ").strip()
            department_id = input("Department ID: ").strip()
            patient_file_no = input("رقم ملف المريض (اختياري): ").strip()
            notes = input("ملاحظات (اختياري): ").strip()

            add_eligibility_request(
                member_id,
                policy_number,
                payer,
                visit_date,
                visit_time,
                department_id,
                patient_file_no,
                "Pending",
                notes,
            )
            print("✅ تم تسجيل طلب الأهلية.")

        elif sub == "2":
            member_id = input("أدخل Member ID: ").strip()
            rows = get_eligibility_by_member(member_id)
            if not rows:
                print("لا توجد طلبات لهذا العضو.")
            else:
                for e in rows:
                    print(
                        f"ID: {e['eligibility_id']} | Member: {e['member_id']} | "
                        f"Policy: {e['policy_number']} | Payer: {e['payer']} | "
                        f"Date: {e['visit_date']} {e['visit_time']} | "
                        f"Dept: {e['department_id']} | Status: {e['status']} | "
                        f"Notes: {e['notes']}"
                    )

        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")


# =========================
# إدارة الموافقات
# =========================

def approval_menu():
    while True:
        print("\n-- إدارة الموافقات --")
        print("1. إجراء موافقة Out-patient")
        print("2. إجراء موافقة In-patient")
        print("3. إجراء موافقة Dental")
        print("4. إجراء موافقة Optical")
        print("5. إجراء موافقة Delivery")
        print("6. استعلام عن موافقة برقم المرجع")
        print("7. استعلام ملخص موافقات مريض")
        print("0. عودة")
        sub = input("اختر: ").strip()

        if sub in ("1", "2", "3", "4", "5"):
            if sub == "1":
                approval_type = "OUT"
            elif sub == "2":
                approval_type = "IN"
            elif sub == "3":
                approval_type = "DENTAL"
            elif sub == "4":
                approval_type = "OPTICAL"
            else:
                approval_type = "DELIVERY"

            patient_file_no = input("رقم ملف المريض: ").strip()
            member_id = input("Member ID: ").strip()
            policy_number = input("Policy Number: ").strip()
            transaction_type = input("Transaction type: ").strip()
            visit_type = input("Visit type: ").strip()
            department = input("Department: ").strip()

            gender = input("Gender: ").strip()
            age = int(input("Age: ").strip() or 0)
            nationality = input("Nationality: ").strip()
            physician_code = input("Physician code: ").strip()
            physician_id = input("Physician ID: ").strip()
            physician_category = input("Physician category: ").strip()

            duration_of_illness = int(
                input("Duration of illness (days): ").strip() or 0
            )
            temp = float(input("Temp: ").strip() or 0)
            bp = input("BP: ").strip()
            pulse = int(input("Pulse: ").strip() or 0)
            resp_rate = int(input("Resp. rate: ").strip() or 0)
            weight = float(input("Weight: ").strip() or 0)

            diagnosis_code = input("Diagnosis code: ").strip()
            diagnosis_description = input("Diagnosis description: ").strip()
            chief_complaint = input(
                "Chief complaint and main symptoms: "
            ).strip()
            significant_signs = input("Significant signs: ").strip()
            other_condition = input("Other condition: ").strip()
            possible_line_of_treatment = input(
                "Possible line of treatment: "
            ).strip()
            provider_comment_on_treatment = input(
                "Provider comment on treatment: "
            ).strip()
            provider_comments_on_estimated_cost = input(
                "Provider comments on estimated cost: "
            ).strip()
            provider_additional_info = input(
                "Provider additional information: "
            ).strip()

            dental_illness_type = ""
            if approval_type == "DENTAL":
                dental_illness_type = input(
                    "Illness type (Dental): "
                ).strip()

            estimated_cost = float(
                input("Estimated cost (SG): ").strip() or 0
            )
            total_cost = float(
                input("Total requested cost (SG): ").strip() or 0
            )

            approval_status = input(
                "حالة الموافقة (Approved/Not Approved/Pending/...): "
            ).strip()
            approval_date = input(
                "تاريخ الموافقة (yyyy-mm-dd): "
            ).strip()
            notes = input("ملاحظات إضافية (اختياري): ").strip()
            elig_text = input(
                "رقم طلب الأهلية (إن وجد، اتركه فارغًا): "
            ).strip()
            eligibility_id = int(elig_text) if elig_text.isdigit() else None

            approval_id = add_approval(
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
            )

            print(f"✅ تم تسجيل الموافقة. رقم المرجع هو: {approval_id}")

            while True:
                more = input(
                    "هل تريد إضافة خدمة لهذه الموافقة؟ (y/n): "
                ).strip().lower()
                if more != "y":
                    break

                service_date = input(
                    "Service date (yyyy-mm-dd): "
                ).strip()
                service_code = input("Service code: ").strip()
                service_description = input(
                    "Service description: "
                ).strip()
                unit_type = input(
                    "Unit type (مثلاً: Visit / Session / Unit): "
                ).strip()
                unit_price = float(
                    input("Unit price: ").strip() or 0
                )
                request_cost = float(
                    input(
                        "Request cost (إجمالي تكلفة هذه الخدمة): "
                    ).strip()
                    or 0
                )

                tooth_no = ""
                if approval_type == "DENTAL":
                    tooth_no = input("Tooth number: ").strip()

                comments = input(
                    "ملاحظات على الخدمة (اختياري): "
                ).strip()

                add_approval_service(
                    approval_id,
                    service_date,
                    service_code,
                    service_description,
                    unit_type,
                    unit_price,
                    request_cost,
                    tooth_no,
                    comments,
                )

                print("✅ تم إضافة الخدمة لهذه الموافقة.")

        elif sub == "6":
            ref_id = input("أدخل رقم الموافقة (approval_id): ").strip()
            approvals = [
                a
                for a in get_all_approvals()
                if str(a["approval_id"]) == ref_id
            ]
            if not approvals:
                print("لا توجد موافقة بهذا الرقم.")
            else:
                a = approvals[0]
                print(
                    f"ID: {a['approval_id']} | ملف: {a['patient_file_no']} | "
                    f"نوع: {a['approval_type']} | الحالة: {a['approval_status']} | "
                    f"التاريخ: {a['approval_date']} | المبلغ: {a['total_cost']} | "
                    f"Member: {a['member_id']} | Policy: {a['policy_number']}"
                )
                print(
                    f"Gender: {a['gender']} | Age: {a['age']} | Nationality: {a['nationality']}"
                )
                print(
                    f"Physician: {a['physician_code']} / {a['physician_id']} / {a['physician_category']}"
                )
                print(
                    f"Vitals: Dur={a['duration_of_illness']}d Temp={a['temp']} "
                    f"BP={a['bp']} Pulse={a['pulse']} Resp={a['resp_rate']} Weight={a['weight']}"
                )
                print(
                    f"Diagnosis: {a['diagnosis_code']} - {a['diagnosis_description']}"
                )
                print(f"Chief complaint: {a['chief_complaint']}")
                print(
                    f"Significant signs: {a['significant_signs']} | Other condition: {a['other_condition']}"
                )
                print(
                    f"Treatment: {a['possible_line_of_treatment']} | "
                    f"Provider comment: {a['provider_comment_on_treatment']}"
                )
                print(
                    f"Comments on estimated cost: {a['provider_comments_on_estimated_cost']}"
                )
                print(
                    f"Additional info: {a['provider_additional_info']}"
                )
                if a["approval_type"] == "DENTAL":
                    print(
                        f"Dental illness type: {a['dental_illness_type']}"
                    )

                services = get_services_by_approval(a["approval_id"])
                if not services:
                    print("لا توجد خدمات مسجّلة لهذه الموافقة.")
                else:
                    print("تفاصيل الخدمات:")
                    for s in services:
                        print(
                            f" Service ID: {s['service_id']} | Date: {s['service_date']} | "
                            f"Code: {s['service_code']} | Desc: {s['service_description']} | "
                            f"Unit: {s['unit_type']} | Unit price: {s['unit_price']} | "
                            f"Request cost: {s['request_cost']} | Tooth: {s.get('tooth_no', '')} | "
                            f"Comments: {s['comments']}"
                        )

        elif sub == "7":
            file_no = input("أدخل رقم ملف المريض: ").strip()
            approvals = get_approvals_by_patient(file_no)
            if not approvals:
                print("لا توجد موافقات لهذا المريض.")
            else:
                for a in approvals:
                    print(
                        f"ID: {a['approval_id']} | نوع: {a['approval_type']} | "
                        f"الحالة: {a['approval_status']} | التاريخ: {a['approval_date']} | "
                        f"إجمالي التكلفة: {a['total_cost']}"
                    )

        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")


# =========================
# قائمة التقارير
# =========================

def report_menu():
    while True:
        print("\n-- قائمة التقارير --")
        print("1. المرضى حسب شركة التأمين")
        print("2. تقرير المطالبات الشهرية")
        print("3. إجمالي المطالبات حسب الشركة والحالة")
        print("4. المطالبات حسب الحالة فقط")
        print("5. ملف مريض (بيانات أساسية)")
        print("6. مطالبات مريض معيّن")
        print("7. تقرير موافقة مفصل برقم المرجع")
        print("8. ملخص موافقات مريض خلال فترة")
        print("9. تقرير أهلية مريض برقم الأهلية")
        print("10. تقرير صلاحية بطاقة التأمين الصحي")
        print("0. عودة")

        sub = input("اختر: ").strip()

        if sub == "1":
            report_maker.report_patients_by_company()
        elif sub == "2":
            report_maker.report_monthly_claims()
        elif sub == "3":
            report_maker.report_claims_summary()
        elif sub == "4":
            report_maker.report_claims_by_status()
        elif sub == "5":
            file_no = input("رقم ملف المريض: ").strip()
            report_maker.report_patient_profile(file_no)
        elif sub == "6":
            file_no = input("رقم ملف المريض: ").strip()
            report_maker.report_patient_claims_detail(file_no)
        elif sub == "7":
            ref = input("أدخل رقم الموافقة (approval_id): ").strip()
            if ref.isdigit():
                insurance_reports.report_approval_detail(int(ref))
            else:
                print("يجب إدخال رقم صحيح.")
        elif sub == "8":
            file_no = input("رقم ملف المريض: ").strip()
            from_date = input("من تاريخ (yyyy-mm-dd): ").strip()
            to_date = input("إلى تاريخ (yyyy-mm-dd): ").strip()
            insurance_reports.report_approval_summary_by_patient(
                file_no, from_date, to_date
            )
        elif sub == "9":
            eid = input("أدخل رقم طلب الأهلية: ").strip()
            if eid.isdigit():
                insurance_reports.report_eligibility_detail(int(eid))
            else:
                print("يجب إدخال رقم صحيح.")
        elif sub == "10":
            file_no = input("رقم ملف المريض: ").strip()
            insurance_reports.report_insurance_card_validity(file_no)
        elif sub == "0":
            break
        else:
            print("❌ خيار غير صحيح!")





# =========================
# القائمة الرئيسية
# =========================

def main_menu(current_user: dict):
    while True:
        print("\n=== نظام إدارة التأمين الصحي (CLI) ===")
        print("1. إدارة المرضى")
        print("2. إدارة الأطباء")
        print("3. إدارة شركات التأمين")
        if current_user["role"] in ("admin", "insurance_officer"):
            print("4. إدارة المطالبات")
            print("5. التقارير")
            print("6. إدارة الموافقات")
            print("7. إدارة أهلية العضوية")
        if current_user["role"] == "admin":
            print("8. إدارة المستخدمين")
        print("0. خروج")

        choice = input("اختر رقم العملية: ").strip()

        if choice == "1":
            patient_menu()
        elif choice == "2":
            doctor_menu()
        elif choice == "3":
            insurance_menu()
        elif choice == "4" and current_user["role"] in ("admin", "insurance_officer"):
            claim_menu()
        elif choice == "5" and current_user["role"] in ("admin", "insurance_officer"):
            report_menu()
        elif choice == "6" and current_user["role"] in ("admin", "insurance_officer"):
            approval_menu()
        elif choice == "7" and current_user["role"] in ("admin", "insurance_officer"):
            eligibility_menu()
        elif choice == "8" and current_user["role"] == "admin":
            users_menu()
        elif choice == "0":
            print("إلى اللقاء!")
            sys.exit()
        else:
            print("❌ خيار غير صحيح أو غير مسموح لك به!")


if __name__ == "__main__":
    create_user_table()
    create_patients_table()
    create_doctors_table()
    init_claims_schema()
    create_approval_table()
    create_eligibility_table()
    create_approval_services_table()


    # مهم جداً: إنشاء جدول شركات التأمين
    create_insurance_companies_table()

    # جداول الكاتالوج (الشركات الموسّعة + المنتجات + الوثائق)
    create_insurance_catalog_tables()

    conn = get_connection()
    seed_sample_policies_for_product(conn, individual_product_id=1, group_product_id=2)

    logged_in_user = None
    while logged_in_user is None:
        logged_in_user = login_menu()
    main_menu(logged_in_user)
