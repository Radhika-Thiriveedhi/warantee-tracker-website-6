"""Claim submission, editing, assignment, and processing forms."""

from flask_wtf import FlaskForm
from wtforms import FloatField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.forms.mixins import CoreClaimFieldsMixin
from app.utils.constants import CLAIM_STATUSES, PROVIDER_DECISIONS


class SubmitClaimForm(CoreClaimFieldsMixin, FlaskForm):
    registered_product_id = SelectField("Select Registered Product", coerce=int, validators=[DataRequired()])
    preferred_provider_id = SelectField("Preferred Authorized Service Center (Optional)", coerce=int, validators=[Optional()])
    submit = SubmitField("Submit Claim")


class EditClaimForm(CoreClaimFieldsMixin, FlaskForm):
    submit = SubmitField("Update Claim Details")


class UpdateClaimStatusForm(FlaskForm):
    provider_decision = SelectField("Assignment Decision", choices=[(d, d) for d in PROVIDER_DECISIONS], default="Accepted", validators=[DataRequired()])
    status = SelectField("Claim Workflow Status", choices=[(s, s) for s in CLAIM_STATUSES], validators=[DataRequired()])
    estimated_cost = FloatField("Estimated Repair Cost ($)", validators=[Optional(), NumberRange(min=0)])
    covered_amount = FloatField("Warranty Covered Amount ($)", validators=[Optional(), NumberRange(min=0)])
    rejection_reason = TextAreaField("Rejection / Decline Reason (if rejecting)", validators=[Optional(), Length(max=1000)])
    resolution_summary = TextAreaField("Resolution Summary", validators=[Optional(), Length(max=1500)])
    notes = TextAreaField("Status Update Note (Visible in Timeline)", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Update Claim Progress")


class AssignClaimProviderForm(FlaskForm):
    assigned_provider_id = SelectField("Assign Service Provider", coerce=int, validators=[DataRequired()])
    notes = TextAreaField("Assignment Note", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Assign Provider")
