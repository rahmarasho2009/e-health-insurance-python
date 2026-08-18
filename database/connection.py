

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "health_insurance.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    print("DB PATH:", DB_PATH.resolve())
    return conn

def init_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS policy_applications (
            application_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id        INTEGER NOT NULL,
            full_name        TEXT NOT NULL,
            mother_name      TEXT,
            gender           TEXT,
            marital_status   TEXT,
            birth_date       TEXT,
            wilaya           TEXT,
            city             TEXT,
            address          TEXT,
            job_title        TEXT,
            employer_name    TEXT,
            national_id      TEXT,
            insurance_grade  TEXT,
            weight_kg        REAL,
            height_cm        REAL,
            mobile           TEXT,
            email            TEXT,
            customer_type    TEXT,
            status           TEXT DEFAULT 'SUBMITTED',
            created_at       TEXT DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()


def init_companies_schema():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS insurance_companies (
            company_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name           TEXT NOT NULL,
            logo_url       TEXT,
            description    TEXT,
            is_active      INTEGER NOT NULL DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS insurance_products (
            product_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id     INTEGER NOT NULL,
            name           TEXT NOT NULL,
            category       TEXT,
            description    TEXT,
            is_active      INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (company_id) REFERENCES insurance_companies(company_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            policy_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id      INTEGER NOT NULL,
            name            TEXT NOT NULL,
            segment         TEXT NOT NULL,
            min_members     INTEGER,
            max_members     INTEGER,
            base_premium    REAL,
            premium_formula  TEXT,
            is_active       INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (product_id) REFERENCES insurance_products(product_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS policy_applications_catalog (
            application_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id        INTEGER NOT NULL,
            customer_name    TEXT,
            customer_type    TEXT NOT NULL,
            group_name       TEXT,
            members_count    INTEGER,
            contact_mobile   TEXT,
            contact_email    TEXT,
            status           TEXT NOT NULL DEFAULT 'SUBMITTED',
            created_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
        )
    """)

    conn.commit()
    conn.close()


def create_dependents_table():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS dependents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            insured_name TEXT NOT NULL,
            dependent_name TEXT NOT NULL,
            relationship TEXT,
            birth_date TEXT,
            id_number TEXT,
            gender TEXT,
            mobile TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("Dependents table created/verified.")


def create_insurance_catalog_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS insurance_companies_ext (
            company_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            logo_url TEXT,
            description TEXT,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)

    conn.commit()
    conn.close()
    print("Insurance catalog tables created/verified.")


if __name__ == "__main__":
    init_database()
    init_companies_schema()
    create_dependents_table()
    create_insurance_catalog_tables()
