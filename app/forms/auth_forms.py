"""Authentication and password reset forms."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

from app.utils.constants import ROLE_CUSTOMER, ROLE_PROVIDER


class LoginForm(FlaskForm):
    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=160)],
    )
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField(
        "Full Name", validators=[DataRequired(), Length(min=2, max=120)]
    )
    email = StringField(
        "Email Address", validators=[DataRequired(), Email(), Length(max=160)]
    )
    phone = StringField("Phone Number", validators=[Optional(), Length(max=30)])
    role = SelectField(
        "Account Type",
        choices=[
            (ROLE_CUSTOMER, "Customer — Track products & submit claims"),
            (ROLE_PROVIDER, "Service Provider — Process repair claims"),
        ],
        default=ROLE_CUSTOMER,
        validators=[DataRequired()],
    )
    company_name = StringField(
        "Workshop / Service Center Name", validators=[Optional(), Length(max=150)]
    )
    specialization = StringField(
        "Repair Specialization", validators=[Optional(), Length(max=160)]
    )
    service_city = StringField("Service City", validators=[Optional(), Length(max=80)])
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=6, max=128, message="Password must be at least 6 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Create Account")


class ForgotPasswordForm(FlaskForm):
    email = StringField(
        "Registered Email Address",
        validators=[DataRequired(), Email(), Length(max=160)],
    )
    submit = SubmitField("Send Reset Link")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=6, max=128, message="Password must be at least 6 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Reset Password")
