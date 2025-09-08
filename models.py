from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin
import json

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="shop")  # admin, distributor, driver, shop, sales
    phone = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    distributor_id = db.Column(db.Integer, db.ForeignKey('distributor.id'), nullable=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscription.id'), nullable=True)
    
    current_lat = db.Column(db.Float, nullable=True)
    current_lng = db.Column(db.Float, nullable=True)
    last_seen = db.Column(db.DateTime, nullable=True)

    
    def is_admin(self):
        return self.role == "admin"
    
    def is_distributor(self):
        return self.role == "distributor"
    
    def is_team_member(self):
        return self.role in ["driver", "sales", "marketing"]

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"

class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)  
    max_shops = db.Column(db.Integer, nullable=False)
    max_users = db.Column(db.Integer, nullable=False)
    price_monthly = db.Column(db.Float, nullable=False)
    features = db.Column(db.Text, nullable=True)  
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    distributors = db.relationship('Distributor', backref='subscription', lazy=True)

    def __repr__(self):
        return f"<Subscription {self.name}>"


class Distributor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(250), nullable=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscription.id'), nullable=False)
    subscription_start = db.Column(db.DateTime, default=datetime.utcnow)
    subscription_end = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    shops = db.relationship('Shop', backref='distributor', lazy=True)
    team_members = db.relationship('User', backref='distributor_ref', lazy=True)
    routes = db.relationship('Route', backref='distributor', lazy=True)

    def __repr__(self):
        return f"<Distributor {self.company_name}>"

class Shop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    address = db.Column(db.String(250))
    contact_person = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), default="open")  
    distributor_id = db.Column(db.Integer, db.ForeignKey('distributor.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_visited = db.Column(db.DateTime, nullable=True)

    
    orders = db.relationship("Order", backref="shop", lazy=True)
    visits = db.relationship("ShopVisit", backref="shop", lazy=True)

    def __repr__(self):
        return f"<Shop {self.name}>"

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    address = db.Column(db.String(250))
    phone = db.Column(db.String(40))
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    orders = db.relationship("Order", backref="customer", lazy=True)

    def __repr__(self):
        return f"<Customer {self.name}>"


class Route(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    distributor_id = db.Column(db.Integer, db.ForeignKey('distributor.id'), nullable=False)
    assigned_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    start_lat = db.Column(db.Float, nullable=True)
    start_lng = db.Column(db.Float, nullable=True)
    end_lat = db.Column(db.Float, nullable=True)
    end_lng = db.Column(db.Float, nullable=True)
    journey_mode = db.Column(db.String(20), default="vehicle")  
    estimated_time = db.Column(db.Integer, nullable=True) 
    actual_time = db.Column(db.Integer, nullable=True)  
    status = db.Column(db.String(20), default="planned") 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    
    assigned_user = db.relationship("User", foreign_keys=[assigned_user_id])
    route_stops = db.relationship("RouteStop", backref="route", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Route {self.name}>"

class RouteStop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(db.Integer, db.ForeignKey('route.id'), nullable=False)
    shop_id = db.Column(db.Integer, db.ForeignKey('shop.id'), nullable=False)
    sequence_order = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="pending")  
    visited_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    
    shop = db.relationship("Shop", foreign_keys=[shop_id])

    def __repr__(self):
        return f"<RouteStop {self.sequence_order} for Route {self.route_id}>"


class ShopVisit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shop.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    visit_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False)  
    notes = db.Column(db.Text, nullable=True)
    photo_path = db.Column(db.String(200), nullable=True)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    route_id = db.Column(db.Integer, db.ForeignKey('route.id'), nullable=True)
    
    
    user = db.relationship("User", foreign_keys=[user_id])
    route = db.relationship("Route", foreign_keys=[route_id])

    def __repr__(self):
        return f"<ShopVisit {self.shop_id} by {self.user_id} on {self.visit_date}>"

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey("shop.id"), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customer.id"), nullable=False)
    status = db.Column(db.String(30), default="pending")  
    assigned_driver_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    assigned_driver = db.relationship("User", foreign_keys=[assigned_driver_id])

    def __repr__(self):
        return f"<Order {self.id} shop={self.shop_id} customer={self.customer_id} status={self.status}>"