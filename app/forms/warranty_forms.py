"""Warranty creation and extension forms."""

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    FloatField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.utils.constants import WARRANTY_TYPES


class WarrantyForm(FlaskForm):
    registered_product_id = SelectField(
        "Registered Product", coerce=int, validators=[DataRequired()]
    )
    warranty_type = SelectField(
        "Warranty Type",
        choices=[(w, w) for w in WARRANTY_TYPES],
        default="Extended",
        validators=[DataRequired()],
    )
    provider_name = StringField(
        "Coverage Provider", validators=[DataRequired(), Length(max=140)]
    )
    policy_number = StringField(
        "Policy / Certificate Number", validators=[Optional(), Length(max=80)]
    )
    start_date = DateField("Coverage Start Date", validators=[DataRequired()])
    duration_months = IntegerField(
        "Duration (Months)",
        validators=[DataRequired(), NumberRange(min=1, max=240)],
        default=12,
    )
    deductible_amount = FloatField(
        "Service Deductible ($)", validators=[Optional(), NumberRange(min=0)], default=0.0
    )
    is_extended = BooleanField("Mark as Extended Warranty Plan", default=True)
    coverage_details = TextAreaField(
        "Coverage Terms & Inclusions",
        validators=[Optional(), Length(max=1500)],
        default="Covers hardware failure, labor, and authorized replacement parts.",
    )
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Save Warranty Coverage")
