"""User authentication and role model."""

from datetime import datetime, timedelta, timezone
import secrets
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db, login_manager
from app.utils.constants import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_PROVIDER


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default=ROLE_CUSTOMER, index=True)
    phone = db.Column(db.String(30), default="")
    avatar_filename = db.Column(db.String(255), default="")
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    email_verified = db.Column(db.Boolean, default=True, nullable=False)
    reset_token = db.Column(db.String(128), nullable=True, index=True)
    reset_token_expiry = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now_naive, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utc_now_naive, onupdate=utc_now_naive, nullable=False
    )
    last_login_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    customer_profile = db.relationship(
        "CustomerProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    service_provider = db.relationship(
        "ServiceProvider",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    registered_products = db.relationship(
        "RegisteredProduct",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    claims = db.relationship(
        "Claim",
        back_populates="customer",
        foreign_keys="Claim.customer_id",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    activity_logs = db.relationship(
        "ActivityLog",
        back_populates="user",
        lazy="dynamic",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def generate_reset_token(self, ttl_minutes: int = 45) -> str:
        self.reset_token = secrets.token_urlsafe(32)
        self.reset_token_expiry = utc_now_naive() + timedelta(minutes=ttl_minutes)
        return self.reset_token

    def verify_reset_token(self, token: str) -> bool:
        if not token or not self.reset_token or not self.reset_token_expiry:
            return False
        if self.reset_token != token:
            return False
        return utc_now_naive() <= self.reset_token_expiry

    def clear_reset_token(self) -> None:
        self.reset_token = None
        self.reset_token_expiry = None

    @property
    def is_customer(self) -> bool:
        return self.role == ROLE_CUSTOMER

    @property
    def is_provider(self) -> bool:
        return self.role == ROLE_PROVIDER

    @property
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMIN

    @property
    def unread_notifications_count(self) -> int:
        return self.notifications.filter_by(is_read=False).count()

    @property
    def initials(self) -> str:
        parts = [p for p in (self.full_name or "U").split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return parts[0][:2].upper()

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role})>"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
