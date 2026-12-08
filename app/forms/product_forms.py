"""Product registration and edit forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.forms.mixins import CoreProductFieldsMixin
from app.utils.constants import WARRANTY_TYPES


class RegisterProductForm(CoreProductFieldsMixin, FlaskForm):
    catalog_product_id = SelectField("Quick-fill from Product Catalog (Optional)", coerce=int, validators=[Optional()])
    warranty_type = SelectField("Initial Warranty Type", choices=[(w, w) for w in WARRANTY_TYPES], default="Manufacturer", validators=[DataRequired()])
    warranty_provider = StringField("Warranty Provider", validators=[Optional(), Length(max=140)], default="Manufacturer Standard")
    warranty_duration_months = IntegerField("Warranty Duration (Months)", validators=[DataRequired(), NumberRange(min=1, max=240)], default=12)
    warranty_policy_number = StringField("Policy / Registration Code", validators=[Optional(), Length(max=80)])
    invoice_file = FileField("Upload Invoice or Receipt (PDF/Image)", validators=[Optional(), FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or image files only.")])
    submit = SubmitField("Register Product & Activate Warranty")


class EditProductForm(CoreProductFieldsMixin, FlaskForm):
    submit = SubmitField("Save Product Changes")
