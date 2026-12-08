"""Authentication routes: login, registration, logout, and password recovery."""

from datetime import datetime, timezone
from urllib.parse import urlparse
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from extensions import db
from app.forms.auth_forms import (
    ForgotPasswordForm,
    LoginForm,
    RegisterForm,
    ResetPasswordForm,
)
from app.models.customer_profile import CustomerProfile
from app.models.service_provider import ServiceProvider
from app.models.user import User
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import ROLE_CUSTOMER, ROLE_PROVIDER

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _safe_next_url(next_target: str | None) -> str | None:
    if not next_target:
        return None
    parsed = urlparse(next_target)
    if parsed.netloc == "" and parsed.scheme == "" and next_target.startswith("/"):
        return next_target
    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(form.password.data):
            flash("We couldn't match that email and password. Please try again.", "danger")
            return render_template("auth/login.html", form=form), 401

        if not user.is_active:
            flash("This account has been deactivated. Contact an administrator for help.", "danger")
            return render_template("auth/login.html", form=form), 403

        user.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
        log_activity(user.id, "USER_LOGIN", "User", user.id, f"{user.email} signed in")
        db.session.commit()

        login_user(user, remember=form.remember_me.data)
        flash(f"Welcome back, {user.full_name.split()[0]}.", "success")

        next_url = _safe_next_url(request.args.get("next"))
        return redirect(next_url or url_for("dashboard.home"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists. Try signing in instead.", "warning")
            return render_template("auth/register.html", form=form), 400

        role = form.role.data if form.role.data in (ROLE_CUSTOMER, ROLE_PROVIDER) else ROLE_CUSTOMER
        user = User(
            full_name=form.full_name.data.strip(),
            email=email,
            phone=(form.phone.data or "").strip(),
            role=role,
            is_active=True,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()

        if role == ROLE_CUSTOMER:
            db.session.add(CustomerProfile(user_id=user.id))
            create_notification(
                user.id,
                "Welcome to ClaimMate",
                "Register your first product and attach its invoice to start automatic warranty tracking.",
                category="system",
                link_url=url_for("products.register_product"),
            )
        else:
            company = (form.company_name.data or "").strip() or f"{user.full_name} Service Center"
            sp = ServiceProvider(
                user_id=user.id,
                company_name=company,
                contact_person=user.full_name,
                email=email,
                phone=user.phone or "Not provided",
                specialization=(form.specialization.data or "Multi-Brand Electronics").strip(),
                service_city=(form.service_city.data or "").strip(),
                is_verified=False,
                is_available=True,
            )
            db.session.add(sp)
            create_notification(
                user.id,
                "Provider Account Created",
                "Your service center profile is pending verification by an administrator before receiving auto-routed claims.",
                category="system",
            )

        log_activity(user.id, "USER_REGISTERED", "User", user.id, f"Registered {role} account for {email}")
        db.session.commit()

        login_user(user)
        flash("Your ClaimMate account is ready!", "success")
        return redirect(url_for("dashboard.home"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout", methods=["POST", "GET"])
@login_required
def logout():
    uid = current_user.id
    email = current_user.email
    logout_user()
    log_activity(uid, "USER_LOGOUT", "User", uid, f"{email} signed out", commit=True)
    flash("You have been signed out cleanly.", "info")
    return redirect(url_for("home.index"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = ForgotPasswordForm()
    reset_preview_url = None
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user:
            token = user.generate_reset_token()
            log_activity(user.id, "PASSWORD_RESET_REQUESTED", "User", user.id, f"Password reset token issued for {email}")
            db.session.commit()
            reset_preview_url = url_for("auth.reset_password", token=token, _external=True)
        flash(
            "If an account matches that email, a password reset link has been generated below for local verification.",
            "info",
        )
    return render_template(
        "auth/forgot_password.html", form=form, reset_preview_url=reset_preview_url
    )


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token: str):
    user = User.query.filter_by(reset_token=token).first()
    if not user or not user.verify_reset_token(token):
        flash("This password reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.clear_reset_token()
        log_activity(user.id, "PASSWORD_RESET_COMPLETED", "User", user.id, f"Password reset completed for {user.email}")
        db.session.commit()
        flash("Your password has been updated. Please sign in with your new password.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", form=form, token=token)
