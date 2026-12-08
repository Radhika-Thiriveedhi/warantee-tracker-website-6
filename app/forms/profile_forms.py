"""User profile and password update forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, EqualTo, Length, NumberRange, Optional


class ProfileUpdateForm(FlaskForm):
    full_name = StringField(
        "Full Name", validators=[DataRequired(), Length(min=2, max=120)]
    )
    phone = StringField("Phone Number", validators=[Optional(), Length(max=30)])
    avatar = FileField(
        "Profile Photo",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Images only.")],
    )

    # Customer fields
    address_line1 = StringField("Address Line 1", validators=[Optional(), Length(max=200)])
    address_line2 = StringField("Address Line 2", validators=[Optional(), Length(max=200)])
    city = StringField("City", validators=[Optional(), Length(max=80)])
    state = StringField("State / Province", validators=[Optional(), Length(max=80)])
    postal_code = StringField("Postal Code", validators=[Optional(), Length(max=24)])
    country = StringField("Country", validators=[Optional(), Length(max=80)])
    preferred_contact = SelectField(
        "Preferred Contact",
        choices=[("email", "Email"), ("phone", "Phone")],
        default="email",
    )
    reminder_days_before = IntegerField(
        "Remind me before warranty expires (days)",
        validators=[Optional(), NumberRange(min=1, max=180)],
        default=30,
    )

    # Service Provider fields
    company_name = StringField("Company / Workshop Name", validators=[Optional(), Length(max=150)])
    specialization = StringField("Specialization", validators=[Optional(), Length(max=160)])
    supported_brands = StringField(
        "Supported Brands (comma-separated)", validators=[Optional(), Length(max=255)]
    )
    service_city = StringField("Service City", validators=[Optional(), Length(max=80)])
    service_state = StringField("Service State", validators=[Optional(), Length(max=80)])
    address = StringField("Workshop Address", validators=[Optional(), Length(max=255)])
    certification_number = StringField("Certification / Accreditation #", validators=[Optional(), Length(max=80)])
    turnaround_days = IntegerField(
        "Estimated Turnaround (days)",
        validators=[Optional(), NumberRange(min=1, max=60)],
        default=5,
    )
    is_available = BooleanField("Accepting new repair assignments", default=True)
    bio = TextAreaField("Workshop Bio / Notes", validators=[Optional(), Length(max=1000)])

    submit = SubmitField("Save Changes")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=6, max=128, message="Password must be at least 6 characters."),
        ],
    )
    confirm_new_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="New passwords must match."),
        ],
    )
    submit = SubmitField("Update Password")
