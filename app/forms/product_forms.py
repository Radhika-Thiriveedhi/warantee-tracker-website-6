"""Product registration and edit forms."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    DateField,
    FloatField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.utils.constants import PRODUCT_CONDITIONS, WARRANTY_TYPES


class RegisterProductForm(FlaskForm):
    catalog_product_id = SelectField(
        "Quick-fill from Product Catalog (Optional)",
        coerce=int,
        validators=[Optional()],
    )
    category_id = SelectField("Product Category", coerce=int, validators=[DataRequired()])
    product_name = StringField(
        "Product Name", validators=[DataRequired(), Length(min=2, max=160)]
    )
    brand = StringField("Brand / Manufacturer", validators=[DataRequired(), Length(max=100)])
    model_number = StringField("Model Number", validators=[DataRequired(), Length(max=100)])
    serial_number = StringField(
        "Serial Number / IMEI", validators=[DataRequired(), Length(min=3, max=120)]
    )
    purchase_date = DateField("Purchase Date", validators=[DataRequired()])
    purchase_price = FloatField(
        "Purchase Price ($)", validators=[Optional(), NumberRange(min=0)]
    )
    seller_name = StringField("Retailer / Seller Name", validators=[Optional(), Length(max=150)])
    seller_location = StringField("Purchase Location / Website", validators=[Optional(), Length(max=150)])
    invoice_number = StringField("Invoice / Order Number", validators=[Optional(), Length(max=80)])
    condition = SelectField(
        "Condition",
        choices=[(c, c) for c in PRODUCT_CONDITIONS],
        default="New",
        validators=[DataRequired()],
    )
    notes = TextAreaField("Product Notes", validators=[Optional(), Length(max=1000)])

    # Initial Warranty fields
    warranty_type = SelectField(
        "Initial Warranty Type",
        choices=[(w, w) for w in WARRANTY_TYPES],
        default="Manufacturer",
        validators=[DataRequired()],
    )
    warranty_provider = StringField(
        "Warranty Provider", validators=[Optional(), Length(max=140)], default="Manufacturer Standard"
    )
    warranty_duration_months = IntegerField(
        "Warranty Duration (Months)",
        validators=[DataRequired(), NumberRange(min=1, max=240)],
        default=12,
    )
    warranty_policy_number = StringField(
        "Policy / Registration Code", validators=[Optional(), Length(max=80)]
    )

    # Optional immediate uploads
    invoice_file = FileField(
        "Upload Invoice or Receipt (PDF/Image)",
        validators=[
            Optional(),
            FileAllowed(["pdf", "png", "jpg", "jpeg", "webp"], "PDF or image files only."),
        ],
    )
    product_image = FileField(
        "Product Photo (Optional)",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Images only.")],
    )
    submit = SubmitField("Register Product & Activate Warranty")


class EditProductForm(FlaskForm):
    category_id = SelectField("Product Category", coerce=int, validators=[DataRequired()])
    product_name = StringField(
        "Product Name", validators=[DataRequired(), Length(min=2, max=160)]
    )
    brand = StringField("Brand / Manufacturer", validators=[DataRequired(), Length(max=100)])
    model_number = StringField("Model Number", validators=[DataRequired(), Length(max=100)])
    serial_number = StringField(
        "Serial Number / IMEI", validators=[DataRequired(), Length(min=3, max=120)]
    )
    purchase_date = DateField("Purchase Date", validators=[DataRequired()])
    purchase_price = FloatField(
        "Purchase Price ($)", validators=[Optional(), NumberRange(min=0)]
    )
    seller_name = StringField("Retailer / Seller Name", validators=[Optional(), Length(max=150)])
    seller_location = StringField("Purchase Location / Website", validators=[Optional(), Length(max=150)])
    invoice_number = StringField("Invoice / Order Number", validators=[Optional(), Length(max=80)])
    condition = SelectField(
        "Condition",
        choices=[(c, c) for c in PRODUCT_CONDITIONS],
        default="New",
        validators=[DataRequired()],
    )
    product_image = FileField(
        "Update Product Photo",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Images only.")],
    )
    notes = TextAreaField("Product Notes", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Save Product Changes")
