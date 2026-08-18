from models.claim import Claim
from controllers.claim_controller import add_claim, get_claim_by_id, get_all_claims, update_claim_status, delete_claim

# إضافة مطالبة جديدة
claim = Claim('C100', 'P001', '2025-11-09', 1000.0, 'pending')
add_claim(claim)

# استعلام مطالبة واحدة
res = get_claim_by_id('C100')
if res:
    print("تفاصيل المطالبة:", res.claim_id, res.amount, res.status)

# استعلام جميع المطالبات
claims_list = get_all_claims()
print("كل المطالبات:")
for c in claims_list:
    print(c.claim_id, c.amount, c.status)

# تحديث حالة مطالبة
update_claim_status('C100', 'approved')

# التحقق بعد التحديث
updated_claim = get_claim_by_id('C100')
if updated_claim:
    print("بعد التحديث:", updated_claim.status)

# حذف مطالبة
delete_claim('C100')

# التأكد من الحذف
print("بعد الحذف:", get_claim_by_id('C100'))

from models.patient import Patient
from controllers.patient_controller import add_patient, get_patient_by_file_no, get_all_patients, update_patient, delete_patient

# إضافة مريض جديد
patient = Patient('PTEST', 'سعيد سالم', '0111122233', 'ذكر', '1980-03-05', 'المتخصصة للتأمين')
add_patient(patient)

# استعلام مريض
p = get_patient_by_file_no('PTEST')
if p:
    print("تفاصيل المريض:", p.file_no, p.name, p.insurance_company)

# استعلام كل المرضى
for p in get_all_patients():
    print("مريض:", p.file_no, p.name)

# تحديث مريض
update_patient('PTEST', name='سعيد عبدالسلام', mobile_no='0111133344')

# تحقق بعد التحديث
p = get_patient_by_file_no('PTEST')
if p:
    print("بعد التحديث:", p.name, p.mobile_no)

# حذف مريض
delete_patient('PTEST')

# التأكد بعد الحذف
print("بعد الحذف:", get_patient_by_file_no('PTEST'))

from models.doctor import Doctor
from controllers.doctor_controller import add_doctor, get_doctor_by_id, get_all_doctors, update_doctor, delete_doctor

# إضافة طبيب
doctor = Doctor('DTEST', 'د. ليلى', 'أطفال', '0555555555')
add_doctor(doctor)

# استعلام طبيب
d = get_doctor_by_id('DTEST')
if d:
    print("تفاصيل الطبيب:", d.doctor_id, d.name, d.specialty)

# استعلام كل الأطباء
for d in get_all_doctors():
    print("طبيب:", d.doctor_id, d.name)

# تحديث طبيب
update_doctor('DTEST', specialty='أطفال وحديثي الولادة', phone='0555566666')

# تحقق بعد التحديث
d = get_doctor_by_id('DTEST')
if d:
    print("بعد التحديث:", d.specialty, d.phone)

# حذف طبيب
delete_doctor('DTEST')

# التأكد بعد الحذف
print("بعد الحذف:", get_doctor_by_id('DTEST'))

from models.insurance_company import InsuranceCompany
from controllers.insurance_company_controller import add_insurance_company, get_insurance_company_by_id, get_all_insurance_companies, update_insurance_company, delete_insurance_company

# إضافة شركة تأمين
company = InsuranceCompany('ICTEST', 'شركة الاختبار', 'تأمين صحي,تأمين سيارات', 'وثيقة A, وثيقة B')
add_insurance_company(company)

# استعلام شركة
c = get_insurance_company_by_id('ICTEST')
if c:
    print("تفاصيل الشركة:", c.company_id, c.name, c.products)

# استعلام جميع الشركات
for c in get_all_insurance_companies():
    print("شركة:", c.company_id, c.name)

# تحديث شركة
update_insurance_company('ICTEST', name='شركة الاختبار المحدودة', products='تأمين صحي')

# تحقق بعد التحديث
c = get_insurance_company_by_id('ICTEST')
if c:
    print("بعد التحديث:", c.name, c.products)

# حذف الشركة
delete_insurance_company('ICTEST')

# التأكد بعد الحذف
print("بعد الحذف:", get_insurance_company_by_id('ICTEST'))
