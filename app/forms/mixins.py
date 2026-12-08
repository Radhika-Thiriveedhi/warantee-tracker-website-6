"""Reusable WTForms field mixins to prevent form field duplication."""

from flask_wtf.file import FileAllowed, FileField
from wtforms import DateField, FloatField, PasswordField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, EqualTo, Length, NumberRange, Optional

from app.utils.constants import CLAIM_PRIORITIES, CLAIM_TYPES, ISSUE_CATEGORIES, PRODUCT_CONDITIONS


class PasswordConfirmMixin:
    """Shared password and confirmation pair for registration and resets."""

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6, max=128, message="Password must be at least 6 characters.")],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )


class CoreClaimFieldsMixin:
    """Shared issue classification and description fields for submit/edit claims."""

    claim_type = SelectField(
        "Claim Request Type",
        choices=[(t, t) for t in CLAIM_TYPES],
        default="Repair",
        validators=[DataRequired()],
    )
    issue_category = SelectField(
        "Issue Category",
        choices=[(c, c) for c in ISSUE_CATEGORIES],
        default="Hardware Failure",
        validators=[DataRequired()],
    )
    issue_title = StringField(
        "Short Issue Summary",
        validators=[DataRequired(), Length(min=4, max=180)],
    )
    issue_description = TextAreaField(
        "Detailed Issue Description",
        validators=[DataRequired(), Length(min=10, max=3000)],
    )
    priority = SelectField(
        "Urgency",
        choices=[(p, p) for p in CLAIM_PRIORITIES],
        default="Medium",
        validators=[DataRequired()],
    )
    attachment = FileField(
        "Attach Photo or Diagnostic File (Optional)",
        validators=[Optional(), FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or images only.")],
    )


class CoreProductFieldsMixin:
    """Shared registered-product metadata fields across create and edit forms."""

    category_id = SelectField("Product Category", coerce=int, validators=[DataRequired()])
    product_name = StringField("Product Name", validators=[DataRequired(), Length(min=2, max=160)])
    brand = StringField("Brand / Manufacturer", validators=[DataRequired(), Length(max=100)])
    model_number = StringField("Model Number", validators=[DataRequired(), Length(max=100)])
    serial_number = StringField("Serial Number / IMEI", validators=[DataRequired(), Length(min=3, max=120)])
    purchase_date = DateField("Purchase Date", validators=[DataRequired()])
    purchase_price = FloatField("Purchase Price ($)", validators=[Optional(), NumberRange(min=0)])
    seller_name = StringField("Retailer / Seller Name", validators=[Optional(), Length(max=150)])
    seller_location = StringField("Purchase Location / Website", validators=[Optional(), Length(max=150)])
    invoice_number = StringField("Invoice / Order Number", validators=[Optional(), Length(max=80)])
    condition = SelectField(
        "Condition",
        choices=[(c, c) for c in PRODUCT_CONDITIONS],
        default="New",
        validators=[DataRequired()],
    )
    product_image = FileField("Product Photo", validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Images only.")])
    notes = TextAreaField("Product Notes", validators=[Optional(), Length(max=1000)])
