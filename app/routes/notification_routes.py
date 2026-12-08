"""In-app notifications inbox and unread badge API routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.models.notification import Notification
from app.services.notification_service import (
    mark_all_notifications_read,
    mark_notification_read,
)

notification_bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@notification_bp.route("/")
@login_required
def notification_list():
    only_unread = request.args.get("unread") == "1"
    q = Notification.query.filter_by(user_id=current_user.id)
    if only_unread:
        q = q.filter_by(is_read=False)
    items = q.order_by(Notification.created_at.desc()).all()
    return render_template(
        "notifications/notification_list.html",
        notifications=items,
        only_unread=only_unread,
    )


@notification_bp.route("/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_read(notif_id: int):
    mark_notification_read(notif_id, current_user.id)
    next_link = request.form.get("next") or request.referrer
    if next_link and next_link.startswith("/"):
        return redirect(next_link)
    return redirect(url_for("notifications.notification_list"))


@notification_bp.route("/mark-all-read", methods=["POST"])
@login_required
def mark_all_read():
    count = mark_all_notifications_read(current_user.id)
    flash(f"Marked {count} notification(s) as read.", "info")
    return redirect(url_for("notifications.notification_list"))


@notification_bp.route("/unread-count")
@login_required
def unread_count():
    return jsonify({"unread": current_user.unread_notifications_count})
