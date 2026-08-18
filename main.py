from database.connection import init_database


def main():
    print("مرحباً بك في نظام حوكمة التأمين الصحي")
    print("=" * 50)

    # تهيئة قاعدة البيانات
    init_database()

    print("النظام جاهز للعمل!")


if __name__ == "__main__":
    main()
