from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, DateField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from models import User
from flask_login import current_user

CATEGORY_CHOICES = [
    ('Electronics', 'Electronics'),
    ('Documents', 'Documents & ID'),
    ('Keys', 'Keys'),
    ('Clothing', 'Clothing & Accessories'),
    ('Wallets', 'Wallets & Purses'),
    ('Pets', 'Pets'),
    ('Other', 'Other')
]

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[Length(max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is already taken. Please choose another.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already registered.')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class ProfileUpdateForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[Length(max=20)])
    submit = SubmitField('Update Profile')

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('That username is already in use.')

    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('That email is already in use.')


class ItemForm(FlaskForm):
    title = StringField('Item Title', validators=[DataRequired(), Length(max=100)])
    category = SelectField('Category', choices=CATEGORY_CHOICES, validators=[DataRequired()])
    description = TextAreaField('Detailed Description', validators=[DataRequired()])
    event_date = DateField('Date Lost / Found', format='%Y-%m-%d', validators=[DataRequired()])
    location = StringField('Location / Area', validators=[DataRequired(), Length(max=150)])
    contact_number = StringField('Contact Phone Number', validators=[DataRequired(), Length(max=20)])
    image = FileField('Item Image', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'webp', 'gif'])])
    submit = SubmitField('Submit Report')


class ClaimForm(FlaskForm):
    message = TextAreaField('Proof of Ownership / Additional Details', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Submit Claim Request')