from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

from controllers.insurance_catalog_controller import get_connection


def seed_companies(cur):
    companies_to_seed = [
        # شركة المتخصصة – مع لوقو ووصف عام
        (
            "1",
            "المتخصصة للتأمين الطبي",
            "/static/img/specialized_logo.png",
            "برامج تأمين طبي متكاملة للأفراد والعائلات والمجموعات؛ الوثائق: برونزية، ذهبية، VIP.",
        ),
        (
            "2",
            "المتحدة للتأمين الطبي",
            None,
            "شركة تأمين طبي تقدم حلولاً للأفراد والشركات.",
        ),
        (
            "3",
            "بوبا للتأمين الصحي",
            None,
            "شركة تأمين صحي بخدمات موجهة للأفراد والعائلات.",
        ),
    ]

    for cid, name, logo_url, desc in companies_to_seed:
        cur.execute(
            "SELECT company_id FROM insurance_companies_ext WHERE company_id = ?",
            (cid,),
        )
        row = cur.fetchone()
        if not row:
            cur.execute(
                """
                INSERT INTO insurance_companies_ext
                    (company_id, name, logo_url, description, is_active)
                VALUES (?, ?, ?, ?, 1)
                """,
                (cid, name, logo_url, desc),
            )
            print(f"✅ تم إنشاء شركة الكاتالوج رقم {cid}: {name}")
        else:
            # تحديث الوصف واللوقو لو كانت موجودة مسبقاً
            cur.execute(
                """
                UPDATE insurance_companies_ext
                SET name = ?, logo_url = ?, description = ?, is_active = 1
                WHERE company_id = ?
                """,
                (name, logo_url, desc, cid),
            )
            print(f"ℹ️ شركة الكاتالوج رقم {cid}: {name} موجودة مسبقًا وتم تحديث بياناتها.")


def seed_products_and_policies(cur):
    # -------------------------
    # منتجات (برامج) التأمين
    # -------------------------
    products = [
        ("برنامج التأمين الطبي للأفراد", "INDIVIDUAL", "برنامج تأمين طبي فردي تجريبي.", "1"),
        ("برنامج التأمين الطبي للعائلات", "MIXED", "برنامج تأمين طبي مخصص للعائلات.", "1"),
        ("برنامج التأمين الطبي للمجموعات", "GROUP", "تأمين طبي للشركات والمجموعات.", "1"),
    ]

    for name, category, desc, company_id in products:
        cur.execute(
            "SELECT product_id FROM insurance_products WHERE name = ?",
            (name,),
        )
        row = cur.fetchone()
        if not row:
            cur.execute(
                """
                INSERT INTO insurance_products
                    (name, category, description, company_id, is_active)
                VALUES (?, ?, ?, ?, 1)
                """,
                (name, category, desc, company_id),
            )
            print(f"✅ تم إنشاء منتج التأمين: {name}")
        else:
            cur.execute(
                """
                UPDATE insurance_products
                SET category = ?, description = ?, company_id = ?, is_active = 1
                WHERE name = ?
                """,
                (category, desc, company_id, name),
            )
            print(f"ℹ️ منتج {name} موجود مسبقًا وتم تحديثه.")

    # الحصول على product_id الفعلي لكل اسم
    name_to_code = {
        "برنامج التأمين الطبي للأفراد": "IND",
        "برنامج التأمين الطبي للعائلات": "FAM",
        "برنامج التأمين الطبي للمجموعات": "GRP",
    }

    cur.execute(
        "SELECT product_id, name FROM insurance_products WHERE name IN (?, ?, ?)",
        tuple(name_to_code.keys()),
    )
    rows = cur.fetchall()
    product_id_by_code = {}
    for pid, pname in rows:
        code = name_to_code[pname]
        product_id_by_code[code] = pid

    pid_ind = product_id_by_code.get("IND")
    pid_fam = product_id_by_code.get("FAM")
    pid_grp = product_id_by_code.get("GRP")

    # -------------------------
    # وثائق لكل برنامج
    # -------------------------

    # -------------------------
    # وثائق لكل برنامج
    # -------------------------

    # -------------------------
    # وثائق لكل برنامج
    # -------------------------
    policies = [
        # وثائق برنامج الأفراد
        ("طبي فردي – VIP", pid_ind, "INDIVIDUAL", 1, 1, 20000.0, "SG"),
        ("طبي فردي – برونزية", pid_ind, "INDIVIDUAL", 1, 1, 10000.0, "SG"),
        ("طبي فردي – ذهبية", pid_ind, "INDIVIDUAL", 1, 1, 15000.0, "SG"),

        # وثائق برنامج العائلات
        ("طبي عائلي – VIP", pid_fam, "FAMILY", 2, 6, 20000.0, "SG"),
        ("طبي عائلي – برونزية", pid_fam, "FAMILY", 2, 6, 12000.0, "SG"),
        ("طبي عائلي – ذهبية", pid_fam, "FAMILY", 2, 6, 16000.0, "SG"),

        # وثائق برنامج المجموعات
        ("طبي جماعي – VIP", pid_grp, "GROUP", 5, 50, 16000.0, "SG"),
        ("طبي جماعي – برونزية", pid_grp, "GROUP", 5, 50, 8000.0, "SG"),
        ("طبي جماعي – ذهبية", pid_grp, "GROUP", 5, 50, 12000.0, "SG"),
    ]

    for name, product_id, segment, min_m, max_m, premium, currency in policies:
        if product_id is None:
            continue

        # نبحث بالاسم فقط
        cur.execute(
            "SELECT policy_id FROM policies WHERE name = ?",
            (name,),
        )
        row = cur.fetchone()
        if not row:
            cur.execute(
                """
                INSERT INTO policies
                    (name, product_id, segment,
                     min_members, max_members,
                     base_premium, currency, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (name, product_id, segment, min_m, max_m, premium, currency),
            )
            print(f"✅ تم إنشاء وثيقة: {name}")
        else:
            cur.execute(
                """
                UPDATE policies
                SET product_id = ?, segment = ?,
                    min_members = ?, max_members = ?,
                    base_premium = ?, currency = ?, is_active = 1
                WHERE name = ?
                """,
                (product_id, segment, min_m, max_m, premium, currency, name),
            )
            print(f"ℹ️ وثيقة {name} موجودة مسبقًا وتم تحديثها.")


def main():
    conn = get_connection()
    cur = conn.cursor()

    seed_companies(cur)
    seed_products_and_policies(cur)

    conn.commit()
    conn.close()
    print("✅ تم إنهاء تهيئة كاتالوج شركات التأمين والبرامج والوثائق.")

if __name__ == "__main__":
    main()
