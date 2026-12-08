"""Role-based route access decorators."""

from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

from app.utils.constants import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_PROVIDER


def role_required(*roles):
    """Ensure authenticated active user holds one of the allowed roles."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if not current_user.is_active:
                flash("Your account is currently deactivated.", "danger")
                abort(403)
            if current_user.role not in roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped

    return decorator


def customer_required(view_func):
    return role_required(ROLE_CUSTOMER)(view_func)


def provider_required(view_func):
    return role_required(ROLE_PROVIDER)(view_func)


def admin_required(view_func):
    return role_required(ROLE_ADMIN)(view_func)
