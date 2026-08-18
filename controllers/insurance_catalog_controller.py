# controllers/insurance_catalog_controller.py

from database.connection import get_connection


def _dictfetchall(cursor):
    """
    تحويل نتيجة الاستعلام إلى قائمة قواميس.
    """
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_all_companies(active_only: bool = True):
    """
    دالة عامة لإرجاع كل الشركات (تُستخدم من الويب والـ CLI).
    """
    conn = get_connection()
    cur = conn.cursor()

    if active_only:
        cur.execute(
            """
            SELECT company_id, name, logo_url, description, is_active
            FROM insurance_companies
            WHERE is_active = 1
            ORDER BY name;
            """
        )
    else:
        cur.execute(
            """
            SELECT company_id, name, logo_url, description, is_active
            FROM insurance_companies
            ORDER BY name;
            """
        )

    rows = _dictfetchall(cur)
    conn.close()
    return rows


def create_insurance_catalog_tables() -> None:
    conn = get_connection()
    cur = conn.cursor()

    # 1) جدول الشركات الموسَّع
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS insurance_companies_ext (
            company_id TEXT PRIMARY KEY,
            name       TEXT NOT NULL,
            logo_url   TEXT,
            description TEXT,
            is_active  INTEGER NOT NULL DEFAULT 1
        );
        """
    )

    # 2) جدول المنتجات (Medical / Dental / ...)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS insurance_products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id TEXT NOT NULL,
            name       TEXT NOT NULL,
            category   TEXT NOT NULL, -- INDIVIDUAL / GROUP / MIXED
            description TEXT,
            is_active  INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (company_id)
                REFERENCES insurance_companies_ext(company_id)
                ON DELETE CASCADE
        );
        """
    )

    # 3) جدول الوثائق (الباقة نفسها)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS policies (
            policy_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            name        TEXT NOT NULL, -- اسم الوثيقة
            segment     TEXT NOT NULL, -- INDIVIDUAL / GROUP
            min_members INTEGER,
            max_members INTEGER,
            base_premium REAL,
            currency    TEXT DEFAULT 'SAR',
            is_active   INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (product_id)
                REFERENCES insurance_products(product_id)
                ON DELETE CASCADE
        );
        """
    )

    # 4) طلب اشتراك صاحب الوثيقة (فردي أو مجموعة)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS policy_applications (
            application_id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id      INTEGER NOT NULL,
            -- بيانات صاحب الوثيقة كما في النماذج
            full_name      TEXT NOT NULL,
            mother_name    TEXT,
            gender         TEXT,
            marital_status TEXT,
            birth_date     TEXT,
            wilaya         TEXT,
            city           TEXT,
            address        TEXT,
            job_title      TEXT,
            employer_name  TEXT,
            national_id    TEXT,
            insurance_grade TEXT,
            weight_kg      REAL,
            height_cm      REAL,
            -- بيانات التواصل
            mobile         TEXT,
            email          TEXT,
            -- نوع العميل وحالة الطلب
            customer_type  TEXT NOT NULL, -- INDIVIDUAL / GROUP
            status         TEXT NOT NULL, -- SUBMITTED / UNDER_REVIEW / APPROVED / REJECTED
            created_at     TEXT NOT NULL,
            FOREIGN KEY (policy_id)
                REFERENCES policies(policy_id)
                ON DELETE CASCADE
        );
        """
    )

    # 5) أفراد/تابعون (العامل / المعال)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS application_members (
            member_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            full_name      TEXT NOT NULL,
            gender         TEXT,
            birth_date     TEXT,
            wilaya         TEXT,
            city           TEXT,
            job_title      TEXT,
            national_id    TEXT,
            social_status  TEXT,
            insurance_grade TEXT,
            weight_kg      REAL,
            height_cm      REAL,
            relation_to_holder TEXT,
            FOREIGN KEY (application_id)
                REFERENCES policy_applications(application_id)
                ON DELETE CASCADE
        );
        """
    )

    # 6) بيانات المجموعات / المنشآت
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS group_applications (
            group_app_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            company_name   TEXT NOT NULL,
            activity_type  TEXT,
            commercial_reg_no TEXT,
            tax_no         TEXT,
            address        TEXT,
            city           TEXT,
            wilaya         TEXT,
            po_box         TEXT,
            contact_person_name TEXT,
            contact_job_title   TEXT,
            contact_mobile      TEXT,
            contact_phone       TEXT,
            contact_email       TEXT,
            employees_count     INTEGER,
            FOREIGN KEY (application_id)
                REFERENCES policy_applications(application_id)
                ON DELETE CASCADE
        );
        """
    )

    # 7) تجديد الوثيقة
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS policy_renewals (
            renewal_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            registration_no TEXT,
            holder_name   TEXT,
            old_start_date TEXT,
            old_end_date   TEXT,
            new_end_date   TEXT,
            insurance_grade TEXT,
            region_no      TEXT,
            created_at     TEXT NOT NULL,
            FOREIGN KEY (application_id)
                REFERENCES policy_applications(application_id)
                ON DELETE CASCADE
        );
        """
    )

    conn.commit()
    conn.close()


# ===========================
# المنتجات والوثائق (للاستخدام في app.py)
# ===========================

def get_company_products(company_id: int):
    """
    إرجاع كل المنتجات التابعة لشركة معينة.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT product_id,
               company_id,
               name,
               category,
               description,
               is_active
        FROM insurance_products
        WHERE company_id = ?
        ORDER BY name;
        """,
        (company_id,),
    )
    rows = _dictfetchall(cur)
    conn.close()
    return rows


def get_product_policies(product_id: int):
    """
    إرجاع كل الوثائق التابعة لمنتج معيّن.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT policy_id,
               product_id,
               name,
               segment,
               min_members,
               max_members,
               base_premium,
               currency,
               is_active
        FROM policies
        WHERE product_id = ?
        ORDER BY name;
        """,
        (product_id,),
    )
    rows = _dictfetchall(cur)
    conn.close()
    return rows
def add_policy(conn, product_id, name, segment, min_members, max_members, base_premium):
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO policies (
            product_id,
            name,
            segment,
            min_members,
            max_members,
            base_premium
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (product_id, name, segment, min_members, max_members, base_premium),
    )
    conn.commit()


def seed_sample_policies_for_product(conn, individual_product_id, group_product_id):
    """
    إضافة وثائق سيلفر/جولد/بلاتينيوم لبرنامجين:
    - individual_product_id : برنامج الأفراد
    - group_product_id      : برنامج المجموعات
    """

    # وثائق للأفراد
    add_policy(
        conn,
        product_id=individual_product_id,
        name="طبي فردي – سيلفر",
        segment="INDIVIDUAL",
        min_members=1,
        max_members=1,
        base_premium=10000,  # 10,000 جنيه مثلاً
    )
    add_policy(
        conn,
        product_id=individual_product_id,
        name="طبي فردي – جولد",
        segment="INDIVIDUAL",
        min_members=1,
        max_members=1,
        base_premium=15000,
    )
    add_policy(
        conn,
        product_id=individual_product_id,
        name="طبي فردي – بلاتينيوم",
        segment="INDIVIDUAL",
        min_members=1,
        max_members=1,
        base_premium=20000,
    )

    # وثائق للمجموعات
    add_policy(
        conn,
        product_id=group_product_id,
        name="طبي جماعي – سيلفر",
        segment="GROUP",
        min_members=5,
        max_members=50,
        base_premium=8000,
    )
    add_policy(
        conn,
        product_id=group_product_id,
        name="طبي جماعي – جولد",
        segment="GROUP",
        min_members=5,
        max_members=50,
        base_premium=12000,
    )
    add_policy(
        conn,
        product_id=group_product_id,
        name="طبي جماعي – بلاتينيوم",
        segment="GROUP",
        min_members=5,
        max_members=50,
        base_premium=16000,
    )
