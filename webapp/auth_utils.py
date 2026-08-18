from functools import wraps
from flask import session, redirect, url_for, flash

def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user"):
                return redirect(url_for("login"))

            user_role = session.get("role")
            if allowed_roles and user_role not in allowed_roles:
                flash("ليس لديك صلاحية للوصول إلى هذه الصفحة.", "warning")
                return redirect(url_for("reports_page"))

            return view(*args, **kwargs)
        return wrapped
    return decorator