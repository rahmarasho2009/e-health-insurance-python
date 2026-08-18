"""
Insurance Company Controller - إدارة شركات التأمين
"""

from database.connection import get_connection


def create_company(name: str, logo_url: str = None, description: str = None, is_active: bool = True) -> int:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO insurance_companies (name, logo_url, description, is_active)
        VALUES (?, ?, ?, ?)
        """,
        (name, logo_url, description, 1 if is_active else 0),
    )

    company_id = cur.lastrowid
    conn.commit()
    conn.close()
    return company_id


def get_all_companies(only_active: bool = True):
    conn = get_connection()
    cur = conn.cursor()

    if only_active:
        cur.execute(
            "SELECT * FROM insurance_companies WHERE is_active = 1 ORDER BY name;"
        )
    else:
        cur.execute(
            "SELECT * FROM insurance_companies ORDER BY name;"
        )

    rows = cur.fetchall()
    conn.close()
    return rows


def get_company_by_id(company_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM insurance_companies WHERE company_id = ?;",
        (company_id,),
    )
    row = cur.fetchone()
    conn.close()
    return row


def update_company(company_id: int, name: str, logo_url: str = None,
                   description: str = None, is_active: bool = True):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE insurance_companies
        SET name = ?, logo_url = ?, description = ?, is_active = ?
        WHERE company_id = ?
        """,
        (name, logo_url, description, 1 if is_active else 0, company_id),
    )

    conn.commit()
    conn.close()

# =========================
# منتجات التأمين
# =========================

def create_product(company_id: int, name: str, category: str = None,
                   description: str = None, is_active: bool = True) -> int:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO insurance_products (company_id, name, category, description, is_active)
        VALUES (?, ?, ?, ?, ?)
        """,
        (company_id, name, category, description, 1 if is_active else 0),
    )

    product_id = cur.lastrowid
    conn.commit()
    conn.close()
    return product_id


def get_products_by_company(company_id: int, only_active: bool = True):
    conn = get_connection()
    cur = conn.cursor()

    if only_active:
        cur.execute(
            """
            SELECT * FROM insurance_products
            WHERE company_id = ? AND is_active = 1
            ORDER BY name;
            """,
            (company_id,),
        )
    else:
        cur.execute(
            """
            SELECT * FROM insurance_products
            WHERE company_id = ?
            ORDER BY name;
            """,
            (company_id,),
        )

    rows = cur.fetchall()
    conn.close()
    return rows


# =========================
# الوثائق (Policies)
# =========================

def create_policy(
    product_id: int,
    name: str,
    segment: str,
    min_members: int = None,
    max_members: int = None,
    base_premium: float = None,
    premium_formula: str = None,
    is_active: bool = True,
) -> int:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO policies (
            product_id, name, segment,
            min_members, max_members,
            base_premium, premium_formula,
            is_active
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            product_id,
            name,
            segment,
            min_members,
            max_members,
            base_premium,
            premium_formula,
            1 if is_active else 0,
        ),
    )

    policy_id = cur.lastrowid
    conn.commit()
    conn.close()
    return policy_id


def get_policies_by_product(product_id: int, only_active: bool = True):
    conn = get_connection()
    cur = conn.cursor()

    if only_active:
        cur.execute(
            """
            SELECT * FROM policies
            WHERE product_id = ? AND is_active = 1
            ORDER BY name;
            """,
            (product_id,),
        )
    else:
        cur.execute(
            """
            SELECT * FROM policies
            WHERE product_id = ?
            ORDER BY name;
            """,
            (product_id,),
        )

    rows = cur.fetchall()
    conn.close()
    return rows


def get_policy_by_id(policy_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM policies WHERE policy_id = ?;",
        (policy_id,),
    )
    row = cur.fetchone()
    conn.close()
    return row


def seed_demo_companies():
    """إنشاء شركات ومنتجات ووثائق تجريبية للاختبار."""

    # شركة 1: المتخصصة للتأمين الطبي
    c1 = create_company("المتخصصة للتأمين الطبي", description="تأمين طبي للأفراد والعائلات والشركات")
    p1 = create_product(c1, "Medical", "INDIVIDUAL", "برامج تأمين طبي  شركات والافراد")
    create_policy(p1, "طبي فردي – سيلفر", "INDIVIDUAL", base_premium=100.0)
    create_policy(p1, "طبي فردي – جولد", "INDIVIDUAL", base_premium=150.0)

    # شركة 2: المتحدة للتأمين الطبي
    c2 = create_company("المتحدة للتأمين الطبي", description="تأمين طبي للافراد والعائلات و للشركات")
    p2 = create_product(c2, "Group Medical", "GROUP", "برامج تأمين طبي للشركات")
    create_policy(p2, "طبي جماعي – عادي", "GROUP", min_members=5, base_premium=80.0)

    # شركة 3: بوبا للتأمين الصحي
    c3 = create_company("بوبا للتأمين الصحي", description="برامج طبية مميزة")
    p3 = create_product(c3, "Premium Medical", "INDIVIDUAL", "برامج طبية مميزة للأفراد")
    create_policy(p3, "بوبا – بلاتينيوم", "INDIVIDUAL", base_premium=200.0)

# في نهاية insurance_company_controller.py مثلاً

from database.connection import get_connection

def create_insurance_companies_table():
    """
    دالة قديمة للـ CLI لإنشاء جدول الشركات؛
    تستدعي نفس SQL المستخدم حالياً في تهيئة الجدول.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS insurance_companies (
            company_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE,
            logo_url     TEXT,
            description  TEXT,
            is_active    INTEGER NOT NULL DEFAULT 1
        );
        """
    )
    conn.commit()
    conn.close()


def add_insurance_company(name, logo_url=None, description=None, is_active=1):
    """
    دالة قديمة لإضافة شركة واحدة، تُستخدم من CLI.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO insurance_companies (name, logo_url, description, is_active)
        VALUES (?, ?, ?, ?);
        """,
        (name, logo_url, description, is_active),
    )
    conn.commit()
    conn.close()


def get_all_insurance_companies():
    """
    دالة قديمة تُعيد كل الشركات؛ تُستخدم من CLI.
    يمكن أن تعيد استخدام get_all_companies إذا كانت موجودة.
    """
    from controllers import insurance_catalog_controller

    return insurance_catalog_controller.get_all_companies(active_only=False)



from flask import render_template, request, redirect, url_for
from database.connection import get_connection


