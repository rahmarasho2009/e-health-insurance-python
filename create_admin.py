from controllers.user_controller import create_user_table, add_user

if __name__ == "__main__":
    create_user_table()
    add_user("admin1", "admin", "1234", "admin", "admin@email.com")
    print("تم إنشاء المستخدم admin / 1234")
