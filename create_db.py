from app import create_app, db
from app.models import User, Shop, Customer, Order, Distributor, Subscription, Route, RouteStop, ShopVisit
from flask_bcrypt import Bcrypt
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    db.create_all()
    
   
    if Subscription.query.count() == 0:
        
        subscriptions = [
            Subscription(
                name="Basic",
                max_shops=1000,
                max_users=5,
                price_monthly=29.99,
                features='["Route Planning", "Basic Tracking", "Up to 1000 shops"]'
            ),
            Subscription(
                name="Standard",
                max_shops=5000,
                max_users=20,
                price_monthly=79.99,
                features='["Advanced Route Optimization", "Real-time Tracking", "Performance Reports", "Up to 5000 shops"]'
            ),
            Subscription(
                name="Enterprise",
                max_shops=999999,
                max_users=999999,
                price_monthly=199.99,
                features='["Unlimited Shops", "Unlimited Users", "API Access", "Priority Support", "Custom Features"]'
            )
        ]
        
        for sub in subscriptions:
            db.session.add(sub)
        
        db.session.commit()
        print("Subscription plans created!")
    
    if Distributor.query.count() == 0:
       
        distributor = Distributor(
            company_name="Metro Distributors",
            contact_person="John Smith",
            email="john@metrodist.com",
            phone="+1-555-0123",
            address="123 Business Ave, City, State 12345",
            subscription_id=2 
        )
        db.session.add(distributor)
        db.session.commit()
        print("Sample distributor created!")
    
    if User.query.count() == 0:
        bcrypt = Bcrypt()
        
        admin = User(
            username="admin",
            email="admin@routeopt.com",
            password_hash=bcrypt.generate_password_hash("admin123").decode("utf-8"),
            role="admin"
        )
        db.session.add(admin)
        
        distributor_user = User(
            username="distributor1",
            email="john@metrodist.com",
            password_hash=bcrypt.generate_password_hash("dist123").decode("utf-8"),
            role="distributor",
            distributor_id=1
        )
        db.session.add(distributor_user)
        
       
        team_members = [
            User(
                username="driver1",
                email="driver1@metrodist.com",
                password_hash=bcrypt.generate_password_hash("driver123").decode("utf-8"),
                role="driver",
                phone="+1-555-0124",
                distributor_id=1
            ),
            User(
                username="sales1",
                email="sales1@metrodist.com",
                password_hash=bcrypt.generate_password_hash("sales123").decode("utf-8"),
                role="sales",
                phone="+1-555-0125",
                distributor_id=1
            ),
            User(
                username="marketing1",
                email="marketing1@metrodist.com",
                password_hash=bcrypt.generate_password_hash("marketing123").decode("utf-8"),
                role="marketing",
                phone="+1-555-0126",
                distributor_id=1
            )
        ]
        
        for member in team_members:
            db.session.add(member)
        
        db.session.commit()
        print("Sample users created!")
    
    if Shop.query.count() == 0:
        
        shops = [
            Shop(
                name="Downtown Convenience Store",
                address="123 Broadway, New York, NY 10001",
                contact_person="Mike Johnson",
                phone="+1-555-1001",
                lat=40.7128, lng=-74.0060,
                distributor_id=1
            ),
            Shop(
                name="Central Market",
                address="456 5th Ave, New York, NY 10018",
                contact_person="Sarah Wilson",
                phone="+1-555-1002",
                lat=40.7589, lng=-73.9851,
                distributor_id=1
            ),
            Shop(
                name="Quick Stop Mart",
                address="789 Times Square, New York, NY 10036",
                contact_person="David Brown",
                phone="+1-555-1003",
                lat=40.7505, lng=-73.9934,
                distributor_id=1
            ),
            Shop(
                name="Corner Store",
                address="321 Park Ave, New York, NY 10010",
                contact_person="Lisa Davis",
                phone="+1-555-1004",
                lat=40.7505, lng=-73.9934,
                distributor_id=1
            ),
            Shop(
                name="Neighborhood Shop",
                address="654 Lexington Ave, New York, NY 10022",
                contact_person="Tom Miller",
                phone="+1-555-1005",
                lat=40.7505, lng=-73.9934,
                distributor_id=1
            )
        ]
        
        for shop in shops:
            db.session.add(shop)
        
        db.session.commit()
        print("Sample shops created!")
    
    if Route.query.count() == 0:
      
        routes = [
            Route(
                name="Morning Downtown Route",
                distributor_id=1,
                assigned_user_id=2,  # driver1
                start_lat=40.7128, start_lng=-74.0060,
                end_lat=40.7589, end_lng=-73.9851,
                journey_mode="vehicle",
                estimated_time=120,
                status="planned"
            ),
            Route(
                name="Afternoon Central Route",
                distributor_id=1,
                assigned_user_id=3,  # sales1
                start_lat=40.7505, start_lng=-73.9934,
                end_lat=40.7505, end_lng=-73.9934,
                journey_mode="walk",
                estimated_time=90,
                status="active"
            )
        ]
        
        for route in routes:
            db.session.add(route)
        
        db.session.commit()
        print("Sample routes created!")
    
    if ShopVisit.query.count() == 0:
        
        visits = [
            ShopVisit(
                shop_id=1,
                user_id=2,
                status="open",
                notes="Shop is open, owner is friendly",
                lat=40.7128, lng=-74.0060,
                route_id=1
            ),
            ShopVisit(
                shop_id=2,
                user_id=3,
                status="closed",
                notes="Shop closed for renovation",
                lat=40.7589, lng=-73.9851,
                route_id=2
            )
        ]
        
        for visit in visits:
            db.session.add(visit)
        
        db.session.commit()
        print("Sample shop visits created!")
    
    print("Database initialized successfully!")
    print("\nSample Login Credentials:")
    print("Admin: admin@routeopt.com / admin123")
    print("Distributor: john@metrodist.com / dist123")
    print("Driver: driver1@metrodist.com / driver123")
    print("Sales: sales1@metrodist.com / sales123")
    print("Marketing: marketing1@metrodist.com / marketing123")