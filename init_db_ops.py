from database.connection import init_companies_schema

if __name__ == "__main__":
    init_companies_schema()
    print("Companies schema created.")
# init_db_ops.py

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "health_insurance.db"

def init_insurance_catalog_tables():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # توسيع جدول الشركات إذا لزم الأمر
    cur.execute("""
        CREATE TABLE IF NOT EXISTS insurance_companies (
            company_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name           TEXT NOT NULL UNIQUE,
            logo_url       TEXT,
            description    TEXT,
            is_active      INTEGER NOT NULL DEFAULT 1
        );
    """)

    # جدول المنتجات
    cur.execute("""
        CREATE TABLE IF NOT EXISTS insurance_products (
            product_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id   INTEGER NOT NULL,
            name         TEXT NOT NULL,
            category     TEXT NOT NULL,      -- INDIVIDUAL / GROUP / OTHER
            description  TEXT,
            FOREIGN KEY (company_id) REFERENCES insurance_companies(company_id)
        );
    """)

    # جدول الوثائق
    cur.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            policy_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id       INTEGER NOT NULL,
            name             TEXT NOT NULL,
            segment          TEXT NOT NULL,  -- INDIVIDUAL / GROUP
            min_members      INTEGER,
            max_members      INTEGER,
            base_premium     REAL NOT NULL,
            premium_formula  TEXT,
            FOREIGN KEY (product_id) REFERENCES insurance_products(product_id)
        );
    """)

    # جدول طلبات الاشتراك
    cur.execute("""
        CREATE TABLE IF NOT EXISTS policy_applications (
            application_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id        INTEGER NOT NULL,
            customer_name    TEXT NOT NULL,
            customer_type    TEXT NOT NULL,      -- INDIVIDUAL / GROUP
            group_name       TEXT,
            members_count    INTEGER,
            contact_mobile   TEXT,
            contact_email    TEXT,
            status           TEXT NOT NULL DEFAULT 'SUBMITTED',
            created_at       TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
        );
    """)

    conn.commit()
    conn.close()



from controllers.insurance_catalog_controller import create_insurance_catalog_tables
from database.connection import get_connection

