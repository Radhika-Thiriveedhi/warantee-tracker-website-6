"""Claim submission, editing, assignment, and processing forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    FloatField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.utils.constants import (
    CLAIM_PRIORITIES,
    CLAIM_STATUSES,
    CLAIM_TYPES,
    ISSUE_CATEGORIES,
    PROVIDER_DECISIONS,
)


class SubmitClaimForm(FlaskForm):
    registered_product_id = SelectField(
        "Select Registered Product", coerce=int, validators=[DataRequired()]
    )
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
    preferred_provider_id = SelectField(
        "Preferred Authorized Service Center (Optional)",
        coerce=int,
        validators=[Optional()],
    )
    attachment = FileField(
        "Attach Photo or Diagnostic File (Optional)",
        validators=[
            Optional(),
            FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or images only."),
        ],
    )
    submit = SubmitField("Submit Claim")


class EditClaimForm(FlaskForm):
    claim_type = SelectField(
        "Claim Request Type",
        choices=[(t, t) for t in CLAIM_TYPES],
        validators=[DataRequired()],
    )
    issue_category = SelectField(
        "Issue Category",
        choices=[(c, c) for c in ISSUE_CATEGORIES],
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
        validators=[DataRequired()],
    )
    attachment = FileField(
        "Add Attachment (Optional)",
        validators=[
            Optional(),
            FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or images only."),
        ],
    )
    submit = SubmitField("Update Claim Details")


class UpdateClaimStatusForm(FlaskForm):
    provider_decision = SelectField(
        "Assignment Decision",
        choices=[(d, d) for d in PROVIDER_DECISIONS],
        default="Accepted",
        validators=[DataRequired()],
    )
    status = SelectField(
        "Claim Workflow Status",
        choices=[(s, s) for s in CLAIM_STATUSES],
        validators=[DataRequired()],
    )
    estimated_cost = FloatField(
        "Estimated Repair Cost ($)", validators=[Optional(), NumberRange(min=0)]
    )
    covered_amount = FloatField(
        "Warranty Covered Amount ($)", validators=[Optional(), NumberRange(min=0)]
    )
    rejection_reason = TextAreaField(
        "Rejection / Decline Reason (if rejecting)", validators=[Optional(), Length(max=1000)]
    )
    resolution_summary = TextAreaField(
        "Resolution Summary", validators=[Optional(), Length(max=1500)]
    )
    notes = TextAreaField(
        "Status Update Note (Visible in Timeline)", validators=[Optional(), Length(max=1000)]
    )
    submit = SubmitField("Update Claim Progress")


class AssignClaimProviderForm(FlaskForm):
    assigned_provider_id = SelectField(
        "Assign Service Provider", coerce=int, validators=[DataRequired()]
    )
    notes = TextAreaField("Assignment Note", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Assign Provider")
