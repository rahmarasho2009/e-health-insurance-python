from database.connection import get_connection


def create_user_table() -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_user(user_id, username, password, role, email=None) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (user_id, username, password, role, email)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, username, password, role, email))
        conn.commit()
        print(f"تم إضافة المستخدم: {username}")
        return True
    except Exception as e:
        print(f"خطأ في إضافة المستخدم: {e}")
        return False
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT user_id, username, password, role, email "
            "FROM users WHERE username = ? AND password = ?",
            (username, password),
        )
        user = cursor.fetchone()
        if user:
            return {"user_id": user[0], "username": user[1], "role": user[3]}
        return None
    finally:
        conn.close()


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT user_id, username, role, email FROM users")
        return cursor.fetchall()
    finally:
        conn.close()
