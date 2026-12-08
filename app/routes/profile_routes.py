"""User profile view, edit, and password management routes."""

import os
from flask import Blueprint, current_app, flash, redirect, render_template, send_file, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.profile_forms import ChangePasswordForm, ProfileUpdateForm
from app.models.customer_profile import CustomerProfile
from app.models.service_provider import ServiceProvider
from app.services.notification_service import log_activity
from app.utils.constants import ALLOWED_IMAGE_EXTENSIONS
from app.utils.file_handler import delete_uploaded_file, resolve_upload_path, save_uploaded_file

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/")
@login_required
def view_profile():
    return render_template("profile/profile.html", user=current_user)


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    form = ProfileUpdateForm()
    if current_user.is_customer and not current_user.customer_profile:
        db.session.add(CustomerProfile(user_id=current_user.id))
        db.session.commit()

    if form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        current_user.phone = (form.phone.data or "").strip()

        if form.avatar.data and getattr(form.avatar.data, "filename", ""):
            if current_user.avatar_filename:
                delete_uploaded_file(current_user.avatar_filename)
            saved = save_uploaded_file(
                form.avatar.data,
                subfolder="product_images",
                allowed_extensions=ALLOWED_IMAGE_EXTENSIONS,
            )
            current_user.avatar_filename = saved["relative_path"]

        if current_user.is_customer and current_user.customer_profile:
            cp = current_user.customer_profile
            cp.address_line1 = (form.address_line1.data or "").strip()
            cp.address_line2 = (form.address_line2.data or "").strip()
            cp.city = (form.city.data or "").strip()
            cp.state = (form.state.data or "").strip()
            cp.postal_code = (form.postal_code.data or "").strip()
            cp.country = (form.country.data or "United States").strip()
            cp.preferred_contact = form.preferred_contact.data or "email"
            cp.reminder_days_before = form.reminder_days_before.data or 30

        elif current_user.is_provider:
            sp = current_user.service_provider
            if not sp:
                sp = ServiceProvider(
                    user_id=current_user.id,
                    company_name=form.company_name.data or current_user.full_name,
                    contact_person=current_user.full_name,
                    email=current_user.email,
                    phone=current_user.phone or "N/A",
                )
                db.session.add(sp)
            sp.company_name = (form.company_name.data or sp.company_name).strip()
            sp.contact_person = current_user.full_name
            sp.phone = current_user.phone or sp.phone
            sp.specialization = (form.specialization.data or sp.specialization).strip()
            sp.supported_brands = (form.supported_brands.data or "").strip()
            sp.service_city = (form.service_city.data or "").strip()
            sp.service_state = (form.service_state.data or "").strip()
            sp.address = (form.address.data or "").strip()
            sp.certification_number = (form.certification_number.data or "").strip()
            sp.turnaround_days = form.turnaround_days.data or 5
            sp.is_available = bool(form.is_available.data)
            sp.bio = (form.bio.data or "").strip()

        log_activity(
            current_user.id,
            "PROFILE_UPDATED",
            "User",
            current_user.id,
            f"Updated profile settings for {current_user.email}",
        )
        db.session.commit()
        flash("Profile saved successfully.", "success")
        return redirect(url_for("profile.view_profile"))

    # Pre-populate form on GET
    if not form.is_submitted():
        form.full_name.data = current_user.full_name
        form.phone.data = current_user.phone
        if current_user.is_customer and current_user.customer_profile:
            cp = current_user.customer_profile
            form.address_line1.data = cp.address_line1
            form.address_line2.data = cp.address_line2
            form.city.data = cp.city
            form.state.data = cp.state
            form.postal_code.data = cp.postal_code
            form.country.data = cp.country
            form.preferred_contact.data = cp.preferred_contact
            form.reminder_days_before.data = cp.reminder_days_before
        elif current_user.is_provider and current_user.service_provider:
            sp = current_user.service_provider
            form.company_name.data = sp.company_name
            form.specialization.data = sp.specialization
            form.supported_brands.data = sp.supported_brands
            form.service_city.data = sp.service_city
            form.service_state.data = sp.service_state
            form.address.data = sp.address
            form.certification_number.data = sp.certification_number
            form.turnaround_days.data = sp.turnaround_days
            form.is_available.data = sp.is_available
            form.bio.data = sp.bio

    pw_form = ChangePasswordForm()
    return render_template("profile/edit_profile.html", form=form, pw_form=pw_form)


@profile_bp.route("/change-password", methods=["POST"])
@login_required
def change_password():
    pw_form = ChangePasswordForm()
    if pw_form.validate_on_submit():
        if not current_user.check_password(pw_form.current_password.data):
            flash("Current password is incorrect.", "danger")
            return redirect(url_for("profile.edit_profile"))
        current_user.set_password(pw_form.new_password.data)
        log_activity(
            current_user.id,
            "PASSWORD_CHANGED",
            "User",
            current_user.id,
            f"Changed account password for {current_user.email}",
        )
        db.session.commit()
        flash("Password updated successfully.", "success")
    else:
        for errs in pw_form.errors.values():
            for err in errs:
                flash(err, "danger")
    return redirect(url_for("profile.edit_profile"))


@profile_bp.route("/avatar/<int:user_id>")
@login_required
def serve_avatar(user_id: int):
    from app.models.user import User

    user = db.session.get(User, user_id)
    if user and user.avatar_filename:
        resolved = resolve_upload_path(user.avatar_filename)
        if resolved and os.path.isfile(resolved):
            return send_file(resolved)
    default_path = os.path.join(
        current_app.static_folder, "images", "default-avatar.png"
    )
    return send_file(default_path)
