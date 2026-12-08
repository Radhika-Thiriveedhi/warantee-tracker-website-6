"""Service record and document upload forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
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

from app.utils.constants import DOCUMENT_TYPES, SERVICE_TYPES


class ServiceRecordForm(FlaskForm):
    registered_product_id = SelectField(
        "Product Serviced", coerce=int, validators=[DataRequired()]
    )
    claim_id = SelectField(
        "Linked Claim (Optional)", coerce=int, validators=[Optional()]
    )
    service_date = DateField("Service Date", validators=[DataRequired()])
    service_type = SelectField(
        "Service Type",
        choices=[(s, s) for s in SERVICE_TYPES],
        default="Warranty Repair",
        validators=[DataRequired()],
    )
    technician_name = StringField(
        "Lead Technician", validators=[Optional(), Length(max=120)]
    )
    diagnosis = TextAreaField(
        "Inspection & Diagnosis", validators=[DataRequired(), Length(min=5, max=2000)]
    )
    work_performed = TextAreaField(
        "Work Performed", validators=[DataRequired(), Length(min=5, max=2000)]
    )
    parts_replaced = StringField(
        "Parts Replaced", validators=[Optional(), Length(max=255)]
    )
    labor_cost = FloatField(
        "Labor Cost ($)", validators=[Optional(), NumberRange(min=0)], default=0.0
    )
    parts_cost = FloatField(
        "Parts Cost ($)", validators=[Optional(), NumberRange(min=0)], default=0.0
    )
    covered_by_warranty = BooleanField("Covered under warranty", default=True)
    warranty_on_repair_days = IntegerField(
        "Post-Repair Warranty (Days)",
        validators=[Optional(), NumberRange(min=0, max=730)],
        default=90,
    )
    next_service_date = DateField(
        "Recommended Next Maintenance Date (Optional)", validators=[Optional()]
    )
    completion_notes = TextAreaField(
        "Customer Completion Notes", validators=[Optional(), Length(max=1500)]
    )
    submit = SubmitField("Save Service Report")


class DocumentUploadForm(FlaskForm):
    registered_product_id = SelectField(
        "Link to Registered Product", coerce=int, validators=[DataRequired()]
    )
    claim_id = SelectField(
        "Link to Claim (Optional)", coerce=int, validators=[Optional()]
    )
    document_type = SelectField(
        "Document Type",
        choices=[(d, d) for d in DOCUMENT_TYPES],
        default="Invoice",
        validators=[DataRequired()],
    )
    title = StringField(
        "Document Title", validators=[DataRequired(), Length(min=2, max=160)]
    )
    file = FileField(
        "Select File (PDF, PNG, JPG, WEBP)",
        validators=[
            FileRequired("Please choose a file to upload."),
            FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or images only."),
        ],
    )
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Upload Document")
