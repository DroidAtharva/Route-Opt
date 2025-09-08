from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from app.forms import RegistrationForm, LoginForm, ShopForm, CustomerForm, OrderForm, DistributorForm, RouteForm, ShopVisitForm, TeamMemberForm, SubscriptionForm
from app import db, bcrypt
from app.models import User, Shop, Customer, Order, Distributor, Route, RouteStop, ShopVisit, Subscription
from flask_login import login_user, current_user, logout_user, login_required
from datetime import datetime, timedelta
import os
from werkzeug.utils import secure_filename

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    
    if request.method == 'POST':
        form = RegistrationForm(request.form)
        if form.validate():
            hashed = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
            user = User(username=form.username.data, email=form.email.data, password_hash=hashed, role=form.role.data)
            db.session.add(user)
            db.session.commit()
            flash("Account created. You can now login.", "success")
            return redirect(url_for("main.login"))
    else:
        form = RegistrationForm()
    
    return render_template("register.html", form=form)

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    
    if request.method == 'POST':
        form = LoginForm(request.form)
        if form.validate():
            user = User.query.filter_by(email=form.email.data).first()
            if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
                login_user(user)
                flash(f"Welcome back, {user.username}", "success")
                next_page = request.args.get("next")
                return redirect(next_page) if next_page else redirect(url_for("main.dashboard"))
            else:
                flash("Login failed. Check email and password.", "danger")
    else:
        form = LoginForm()
    
    return render_template("login.html", form=form)

@bp.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("main.index"))

@bp.route("/dashboard")
@login_required
def dashboard():
    # Calculate real-time statistics
    stats = {
        'total_shops': Shop.query.count(),
        'active_routes': Route.query.filter_by(status='active').count(),
        'team_members': User.query.filter(User.role.in_(['driver', 'sales', 'marketing'])).count(),
        'today_visits': ShopVisit.query.filter(ShopVisit.visit_date >= datetime.now().date()).count()
    }

    return render_template("dashboard.html", user=current_user, stats=stats, config=current_app.config)


@bp.route("/api/dashboard-stats")
@login_required
def dashboard_stats():
    stats = {
        'total_shops': Shop.query.count(),
        'active_routes': Route.query.filter_by(status='active').count(),
        'team_members': User.query.filter(User.role.in_(['driver', 'sales', 'marketing'])).count(),
        'today_visits': ShopVisit.query.filter(ShopVisit.visit_date >= datetime.now().date()).count()
    }
    return jsonify(stats)


@bp.route("/shops")
@login_required
def shops():
    shops = Shop.query.order_by(Shop.created_at.desc()).all()
    return render_template("shops.html", shops=shops)

@bp.route("/shops/new", methods=["GET", "POST"])
@login_required
def new_shop():
    if request.method == 'POST':
        form = ShopForm(request.form)
        if form.validate():
            s = Shop(name=form.name.data, address=form.address.data, lat=form.lat.data, lng=form.lng.data)
            db.session.add(s)
            db.session.commit()
            flash("Shop created.", "success")
            return redirect(url_for("main.shops"))
    else:
        form = ShopForm()
    return render_template("shop_form.html", form=form, action="New Shop")

@bp.route("/shops/<int:shop_id>/edit", methods=["GET", "POST"])
@login_required
def edit_shop(shop_id):
    shop = Shop.query.get_or_404(shop_id)
    
    if request.method == 'POST':
        form = ShopForm(request.form)
        if form.validate():
            shop.name = form.name.data
            shop.address = form.address.data
            shop.lat = form.lat.data
            shop.lng = form.lng.data
            db.session.commit()
            flash("Shop updated.", "success")
            return redirect(url_for("main.shops"))
    else:
        form = ShopForm(obj=shop)
    
    return render_template("shop_form.html", form=form, action="Edit Shop")

@bp.route("/shops/<int:shop_id>/delete", methods=["POST"])
@login_required
def delete_shop(shop_id):
    shop = Shop.query.get_or_404(shop_id)
    db.session.delete(shop)
    db.session.commit()
    flash("Shop deleted.", "info")
    return redirect(url_for("main.shops"))


@bp.route("/customers")
@login_required
def customers():
    customers = Customer.query.order_by(Customer.created_at.desc()).all()
    return render_template("customers.html", customers=customers)

@bp.route("/customers/new", methods=["GET", "POST"])
@login_required
def new_customer():
    if request.method == 'POST':
        form = CustomerForm(request.form)
        if form.validate():
            c = Customer(name=form.name.data, address=form.address.data, phone=form.phone.data, lat=form.lat.data, lng=form.lng.data)
            db.session.add(c)
            db.session.commit()
            flash("Customer created.", "success")
            return redirect(url_for("main.customers"))
    else:
        form = CustomerForm()

    return render_template("customer_form.html", form=form, action="New Customer")

@bp.route("/customers/<int:customer_id>/edit", methods=["GET", "POST"])
@login_required
def edit_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)

    if request.method == 'POST':
        form = CustomerForm(request.form)
        if form.validate():
            customer.name = form.name.data
            customer.address = form.address.data
            customer.phone = form.phone.data
            customer.lat = form.lat.data
            customer.lng = form.lng.data
            db.session.commit()
            flash("Customer updated.", "success")
            return redirect(url_for("main.customers"))
    else:
        form = CustomerForm(obj=customer)

    return render_template("customer_form.html", form=form, action="Edit Customer")

@bp.route("/customers/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    flash("Customer deleted.", "info")
    return redirect(url_for("main.customers"))


@bp.route("/orders")
@login_required
def orders():
    order_list = Order.query.order_by(Order.created_at.desc()).all()
    return render_template("orders.html", orders=order_list)

@bp.route("/orders/new", methods=["GET", "POST"])
@login_required
def new_order():
    if request.method == 'POST':
        form = OrderForm(request.form)
        
        form.shop_id.choices = [(s.id, s.name) for s in Shop.query.order_by(Shop.name).all()]
        form.customer_id.choices = [(c.id, c.name) for c in Customer.query.order_by(Customer.name).all()]
        if form.validate():
            ord = Order(shop_id=form.shop_id.data, customer_id=form.customer_id.data, lat=form.lat.data, lng=form.lng.data)
            db.session.add(ord)
            db.session.commit()
            flash("Order created.", "success")
            return redirect(url_for("main.orders"))
    else:
        form = OrderForm()
    
        form.shop_id.choices = [(s.id, s.name) for s in Shop.query.order_by(Shop.name).all()]
        form.customer_id.choices = [(c.id, c.name) for c in Customer.query.order_by(Customer.name).all()]

    return render_template("order_form.html", form=form, action="Create Order")

@bp.route("/orders/<int:order_id>/edit", methods=["GET", "POST"])
@login_required
def edit_order(order_id):
    order = Order.query.get_or_404(order_id)

    if request.method == 'POST':
        form = OrderForm(request.form)
        
        form.shop_id.choices = [(s.id, s.name) for s in Shop.query.order_by(Shop.name).all()]
        form.customer_id.choices = [(c.id, c.name) for c in Customer.query.order_by(Customer.name).all()]
        if form.validate():
            order.shop_id = form.shop_id.data
            order.customer_id = form.customer_id.data
            order.lat = form.lat.data
            order.lng = form.lng.data
            db.session.commit()
            flash("Order updated.", "success")
            return redirect(url_for("main.orders"))
    else:
        form = OrderForm(obj=order)
    
        form.shop_id.choices = [(s.id, s.name) for s in Shop.query.order_by(Shop.name).all()]
        form.customer_id.choices = [(c.id, c.name) for c in Customer.query.order_by(Customer.name).all()]

    return render_template("order_form.html", form=form, action="Edit Order")

@bp.route("/orders/<int:order_id>/delete", methods=["POST"])
@login_required
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    flash("Order deleted.", "info")
    return redirect(url_for("main.orders"))

@bp.route("/distributors")
@login_required
def distributors():
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))
    
    distributors = Distributor.query.order_by(Distributor.created_at.desc()).all()
    return render_template("distributors.html", distributors=distributors)

@bp.route("/distributors/new", methods=["GET", "POST"])
@login_required
def new_distributor():
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    form = DistributorForm()
    form.subscription_id.choices = [(s.id, f"{s.name} - ${s.price_monthly}/month") for s in Subscription.query.filter_by(is_active=True).all()]

    if request.method == 'POST':
        form = DistributorForm(request.form)
        form.subscription_id.choices = [(s.id, f"{s.name} - ${s.price_monthly}/month") for s in Subscription.query.filter_by(is_active=True).all()]
        if form.validate():
            distributor = Distributor(
                company_name=form.company_name.data,
                contact_person=form.contact_person.data,
                email=form.email.data,
                phone=form.phone.data,
                address=form.address.data,
                subscription_id=form.subscription_id.data
            )
            db.session.add(distributor)
            db.session.commit()
            flash("Distributor created successfully.", "success")
            return redirect(url_for("main.distributors"))

    return render_template("distributor_form.html", form=form, action="New Distributor")

@bp.route("/distributors/<int:distributor_id>/edit", methods=["GET", "POST"])
@login_required
def edit_distributor(distributor_id):
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    distributor = Distributor.query.get_or_404(distributor_id)
    form = DistributorForm()
    form.subscription_id.choices = [(s.id, f"{s.name} - ${s.price_monthly}/month") for s in Subscription.query.filter_by(is_active=True).all()]

    if request.method == 'POST':
        form = DistributorForm(request.form)
        form.subscription_id.choices = [(s.id, f"{s.name} - ${s.price_monthly}/month") for s in Subscription.query.filter_by(is_active=True).all()]
        if form.validate():
            distributor.company_name = form.company_name.data
            distributor.contact_person = form.contact_person.data
            distributor.email = form.email.data
            distributor.phone = form.phone.data
            distributor.address = form.address.data
            distributor.subscription_id = form.subscription_id.data
            db.session.commit()
            flash("Distributor updated successfully.", "success")
            return redirect(url_for("main.distributors"))
    else:
        form = DistributorForm(obj=distributor)

    return render_template("distributor_form.html", form=form, action="Edit Distributor")

@bp.route("/distributors/<int:distributor_id>/delete", methods=["POST"])
@login_required
def delete_distributor(distributor_id):
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    distributor = Distributor.query.get_or_404(distributor_id)
    db.session.delete(distributor)
    db.session.commit()
    flash("Distributor deleted.", "info")
    return redirect(url_for("main.distributors"))
@bp.route("/routes")
@login_required
def routes():
    if current_user.is_distributor():
        routes = Route.query.filter_by(distributor_id=current_user.distributor_id).order_by(Route.created_at.desc()).all()
    elif current_user.is_admin():
        routes = Route.query.order_by(Route.created_at.desc()).all()
    else:
        routes = Route.query.filter_by(assigned_user_id=current_user.id).order_by(Route.created_at.desc()).all()

    return render_template("routes.html", routes=routes, config=current_app.config)

@bp.route("/routes/new", methods=["GET", "POST"])
@login_required
def new_route():
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    if request.method == 'POST':
        form = RouteForm(request.form)
        if current_user.is_distributor():
            form.assigned_user_id.choices = [(u.id, f"{u.username} ({u.role})") for u in User.query.filter_by(distributor_id=current_user.distributor_id, role='driver').all()]
        else:
            form.assigned_user_id.choices = []  # Ensure choices are set for admin users
        if form.validate():
            route = Route(
                name=form.name.data,
                distributor_id=current_user.distributor_id if current_user.is_distributor() else 1,  # Default for admin
                assigned_user_id=form.assigned_user_id.data,
                start_lat=form.start_lat.data,
                start_lng=form.start_lng.data,
                end_lat=form.end_lat.data,
                end_lng=form.end_lng.data,
                journey_mode=form.journey_mode.data
            )
            db.session.add(route)
            db.session.commit()
            flash("Route created successfully.", "success")
            return redirect(url_for("main.routes"))
    else:
        form = RouteForm()
        if current_user.is_distributor():
            form.assigned_user_id.choices = [(u.id, f"{u.username} ({u.role})") for u in User.query.filter_by(distributor_id=current_user.distributor_id, role='driver').all()]
        else:
            form.assigned_user_id.choices = []  # Ensure choices are set for admin users

    return render_template("route_form.html", form=form, action="New Route")

@bp.route("/routes/<int:route_id>/edit", methods=["GET", "POST"])
@login_required
def edit_route(route_id):
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    route = Route.query.get_or_404(route_id)

    if request.method == 'POST':
        form = RouteForm(request.form)
        if current_user.is_distributor():
            form.assigned_user_id.choices = [(u.id, f"{u.username} ({u.role})") for u in User.query.filter_by(distributor_id=current_user.distributor_id, role='driver').all()]
        else:
            form.assigned_user_id.choices = []  # Ensure choices are set for admin users
        if form.validate():
            route.name = form.name.data
            route.assigned_user_id = form.assigned_user_id.data
            route.start_lat = form.start_lat.data
            route.start_lng = form.start_lng.data
            route.end_lat = form.end_lat.data
            route.end_lng = form.end_lng.data
            route.journey_mode = form.journey_mode.data
            db.session.commit()
            flash("Route updated successfully.", "success")
            return redirect(url_for("main.routes"))
    else:
        form = RouteForm(obj=route)
        if current_user.is_distributor():
            form.assigned_user_id.choices = [(u.id, f"{u.username} ({u.role})") for u in User.query.filter_by(distributor_id=current_user.distributor_id, role='driver').all()]
        else:
            form.assigned_user_id.choices = []  # Ensure choices are set for admin users

    return render_template("route_form.html", form=form, action="Edit Route")

@bp.route("/routes/<int:route_id>/delete", methods=["POST"])
@login_required
def delete_route(route_id):
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    route = Route.query.get_or_404(route_id)
    db.session.delete(route)
    db.session.commit()
    flash("Route deleted.", "info")
    return redirect(url_for("main.routes"))

@bp.route("/team-members")
@login_required
def team_members():
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))
    
    if current_user.is_distributor():
        team_members = User.query.filter_by(distributor_id=current_user.distributor_id).filter(User.role.in_(['driver', 'sales', 'marketing'])).all()
    else:
        team_members = User.query.filter(User.role.in_(['driver', 'sales', 'marketing'])).all()
    
    return render_template("team_members.html", team_members=team_members)

@bp.route("/team-members/new", methods=["GET", "POST"])
@login_required
def new_team_member():
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    if request.method == 'POST':
        form = TeamMemberForm(request.form)
        if form.validate():
            hashed = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
            team_member = User(
                username=form.username.data,
                email=form.email.data,
                password_hash=hashed,
                role=form.role.data,
                phone=form.phone.data,
                distributor_id=current_user.distributor_id if current_user.is_distributor() else 1
            )
            db.session.add(team_member)
            db.session.commit()
            flash("Team member added successfully.", "success")
            return redirect(url_for("main.team_members"))
    else:
        form = TeamMemberForm()

    return render_template("team_member_form.html", form=form, action="Add Team Member")

@bp.route("/team-members/<int:team_member_id>/edit", methods=["GET", "POST"])
@login_required
def edit_team_member(team_member_id):
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    team_member = User.query.get_or_404(team_member_id)

    if request.method == 'POST':
        form = TeamMemberForm(request.form)
        if form.validate():
            team_member.username = form.username.data
            team_member.email = form.email.data
            team_member.phone = form.phone.data
            team_member.role = form.role.data
            if form.password.data:
                team_member.password_hash = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
            db.session.commit()
            flash("Team member updated successfully.", "success")
            return redirect(url_for("main.team_members"))
    else:
        form = TeamMemberForm(obj=team_member)

    return render_template("team_member_form.html", form=form, action="Edit Team Member")

@bp.route("/team-members/<int:team_member_id>/delete", methods=["POST"])
@login_required
def delete_team_member(team_member_id):
    if not (current_user.is_distributor() or current_user.is_admin()):
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    team_member = User.query.get_or_404(team_member_id)
    db.session.delete(team_member)
    db.session.commit()
    flash("Team member deleted.", "info")
    return redirect(url_for("main.team_members"))

# Shop Visit Recording
@bp.route("/record-visit", methods=["GET", "POST"])
@login_required
def record_visit():
    if not current_user.is_team_member():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    if request.method == 'POST':
        form = ShopVisitForm(request.form)
        if current_user.distributor_id:
            form.shop_id.choices = [(s.id, s.name) for s in Shop.query.filter_by(distributor_id=current_user.distributor_id).all()]
        if form.validate():
            visit = ShopVisit(
                shop_id=form.shop_id.data,
                user_id=current_user.id,
                status=form.status.data,
                notes=form.notes.data,
                lat=form.lat.data,
                lng=form.lng.data
            )
            db.session.add(visit)

           
            shop = Shop.query.get(form.shop_id.data)
            shop.status = form.status.data
            shop.last_visited = datetime.utcnow()

            db.session.commit()
            flash("Visit recorded successfully.", "success")
            return redirect(url_for("main.record_visit"))
    else:
        form = ShopVisitForm()
        if current_user.distributor_id:
            form.shop_id.choices = [(s.id, s.name) for s in Shop.query.filter_by(distributor_id=current_user.distributor_id).all()]

    return render_template("shop_visit_form.html", form=form, action="Record Visit")

@bp.route("/record-visit/<int:visit_id>/edit", methods=["GET", "POST"])
@login_required
def edit_visit(visit_id):
    if not current_user.is_team_member():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    visit = ShopVisit.query.get_or_404(visit_id)

    if request.method == 'POST':
        form = ShopVisitForm(request.form)
        if current_user.distributor_id:
            form.shop_id.choices = [(s.id, s.name) for s in Shop.query.filter_by(distributor_id=current_user.distributor_id).all()]
        if form.validate():
            visit.shop_id = form.shop_id.data
            visit.status = form.status.data
            visit.notes = form.notes.data
            visit.lat = form.lat.data
            visit.lng = form.lng.data
            db.session.commit()
            flash("Visit updated successfully.", "success")
            return redirect(url_for("main.record_visit"))
    else:
        form = ShopVisitForm(obj=visit)
        if current_user.distributor_id:
            form.shop_id.choices = [(s.id, s.name) for s in Shop.query.filter_by(distributor_id=current_user.distributor_id).all()]

    return render_template("shop_visit_form.html", form=form, action="Edit Visit")

@bp.route("/record-visit/<int:visit_id>/delete", methods=["POST"])
@login_required
def delete_visit(visit_id):
    if not current_user.is_team_member():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    visit = ShopVisit.query.get_or_404(visit_id)
    db.session.delete(visit)
    db.session.commit()
    flash("Visit deleted.", "info")
    return redirect(url_for("main.record_visit"))

@bp.route("/subscriptions")
@login_required
def subscriptions():
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))
    
    subscriptions = Subscription.query.order_by(Subscription.price_monthly).all()
    return render_template("subscriptions.html", subscriptions=subscriptions)

@bp.route("/subscriptions/new", methods=["GET", "POST"])
@login_required
def new_subscription():
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    form = SubscriptionForm()

    if request.method == 'POST':
        form = SubscriptionForm(request.form)
        if form.validate():
            subscription = Subscription(
                name=form.name.data,
                max_shops=form.max_shops.data,
                max_users=form.max_users.data,
                price_monthly=form.price_monthly.data,
                features=form.features.data,
                is_active=form.is_active.data
            )
            db.session.add(subscription)
            db.session.commit()
            flash("Subscription plan created successfully.", "success")
            return redirect(url_for("main.subscriptions"))

    return render_template("subscription_form.html", form=form, action="New Subscription Plan")

@bp.route("/subscriptions/<int:subscription_id>/edit", methods=["GET", "POST"])
@login_required
def edit_subscription(subscription_id):
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    subscription = Subscription.query.get_or_404(subscription_id)
    form = SubscriptionForm()

    if request.method == 'POST':
        form = SubscriptionForm(request.form)
        if form.validate():
            subscription.name = form.name.data
            subscription.max_shops = form.max_shops.data
            subscription.max_users = form.max_users.data
            subscription.price_monthly = form.price_monthly.data
            subscription.features = form.features.data
            subscription.is_active = form.is_active.data
            db.session.commit()
            flash("Subscription plan updated successfully.", "success")
            return redirect(url_for("main.subscriptions"))
    else:
        form = SubscriptionForm(obj=subscription)

    return render_template("subscription_form.html", form=form, action="Edit Subscription Plan")

@bp.route("/subscriptions/<int:subscription_id>/delete", methods=["POST"])
@login_required
def delete_subscription(subscription_id):
    if not current_user.is_admin():
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))

    subscription = Subscription.query.get_or_404(subscription_id)
    db.session.delete(subscription)
    db.session.commit()
    flash("Subscription plan deleted.", "info")
    return redirect(url_for("main.subscriptions"))
