from wtforms import Form, StringField, PasswordField, SubmitField, SelectField, FloatField, TextAreaField, IntegerField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, NumberRange
from app.models import User, Distributor, Subscription

class RegistrationForm(Form):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=30)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    role = SelectField("Role", choices=[("shop","Shop"), ("distributor","Distributor"), ("driver","Driver"), ("sales","Sales"), ("admin","Admin")], default="shop")
    submit = SubmitField("Sign Up")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Username already taken.")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Email already registered.")

class LoginForm(Form):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class ShopForm(Form):
    name = StringField("Shop Name", validators=[DataRequired(), Length(max=140)])
    address = StringField("Address", validators=[Optional(), Length(max=250)])
    lat = FloatField("Latitude", validators=[Optional()])
    lng = FloatField("Longitude", validators=[Optional()])
    submit = SubmitField("Save")

class CustomerForm(Form):
    name = StringField("Customer Name", validators=[DataRequired(), Length(max=140)])
    address = StringField("Address", validators=[Optional(), Length(max=250)])
    phone = StringField("Phone", validators=[Optional(), Length(max=40)])
    lat = FloatField("Latitude", validators=[Optional()])
    lng = FloatField("Longitude", validators=[Optional()])
    submit = SubmitField("Save")

class OrderForm(Form):
    shop_id = SelectField("Shop", coerce=int, validators=[DataRequired()])
    customer_id = SelectField("Customer", coerce=int, validators=[DataRequired()])
    lat = FloatField("Latitude", validators=[Optional()])
    lng = FloatField("Longitude", validators=[Optional()])
    submit = SubmitField("Create Order")


class DistributorForm(Form):
    company_name = StringField("Company Name", validators=[DataRequired(), Length(max=100)])
    contact_person = StringField("Contact Person", validators=[DataRequired(), Length(max=100)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    address = TextAreaField("Address", validators=[Optional(), Length(max=250)])
    subscription_id = SelectField("Subscription Plan", coerce=int, validators=[DataRequired()])
    submit = SubmitField("Create Distributor")

class RouteForm(Form):
    name = StringField("Route Name", validators=[DataRequired(), Length(max=100)])
    assigned_user_id = SelectField("Assign to Team Member", coerce=int, validators=[Optional()])
    start_lat = FloatField("Start Latitude", validators=[Optional()])
    start_lng = FloatField("Start Longitude", validators=[Optional()])
    end_lat = FloatField("End Latitude", validators=[Optional()])
    end_lng = FloatField("End Longitude", validators=[Optional()])
    journey_mode = SelectField("Journey Mode", choices=[
        ("walk", "Walk"), ("bike", "Bike"), ("vehicle", "Vehicle")
    ], default="vehicle")
    submit = SubmitField("Create Route")

class ShopVisitForm(Form):
    shop_id = SelectField("Shop", coerce=int, validators=[DataRequired()])
    status = SelectField("Shop Status", choices=[
        ("open", "Open"), ("closed", "Closed"), ("permanently_shut", "Permanently Shut")
    ], validators=[DataRequired()])
    notes = TextAreaField("Notes", validators=[Optional()])
    lat = FloatField("Current Latitude", validators=[Optional()])
    lng = FloatField("Current Longitude", validators=[Optional()])
    submit = SubmitField("Record Visit")

class TeamMemberForm(Form):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=30)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    role = SelectField("Role", choices=[
        ("driver", "Delivery Boy"), ("sales", "Salesman"), ("marketing", "Marketing Executive")
    ], validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Add Team Member")

class SubscriptionForm(Form):
    name = StringField("Plan Name", validators=[DataRequired(), Length(max=50)])
    max_shops = IntegerField("Max Shops", validators=[DataRequired(), NumberRange(min=1)])
    max_users = IntegerField("Max Users", validators=[DataRequired(), NumberRange(min=1)])
    price_monthly = FloatField("Monthly Price", validators=[DataRequired(), NumberRange(min=0)])
    features = TextAreaField("Features (JSON)", validators=[Optional()])
    is_active = BooleanField("Active", default=True)
    submit = SubmitField("Create Subscription Plan")