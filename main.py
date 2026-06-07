import re
import uuid
from pymysql import IntegrityError
import pytz
import datetime
from collections import defaultdict
from flask import Flask, render_template, request, session, redirect,url_for, make_response, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import distinct, text,or_,func
from datetime import date, datetime, time, timedelta, timezone
from flask import make_response
from pytz import timezone


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root@localhost/project'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] =False

db = SQLAlchemy(app)
app.secret_key='YourSecretKey'
# Define your database models here if needed
class Admin(db.Model):
    __tablename__ = 'admin'
    id = db.Column(db.Integer, primary_key=True)
    fullName = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    status= db.Column(db.String(15), nullable=False)
    accountid= db.Column(db.String(100), unique=True, nullable=False)
    passcode = db.Column(db.String(100), unique=True, nullable=False)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    fullName = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(10), unique=True, nullable=False)
    licenseno= db.Column(db.String(25), unique=True, nullable=True)
    email = db.Column(db.String(180), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime,default=datetime.now(pytz.utc), nullable=False)
    status=db.Column(db.String(15),nullable=False)
    
class Driver(db.Model):
    __tablename__ = 'drivers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.String(150), nullable=False)
    licenseno= db.Column(db.String(25), unique=True, nullable=False)
    phoneno = db.Column(db.String(10), unique=True, nullable=False)
    status= db.Column(db.String(20),nullable=False)
    

class Booking(db.Model):
    __tablename__ = 'booking'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False) # Correct foreign key
    fullName = db.Column(db.String(100), nullable=False)
    phoneno = db.Column(db.String(10), nullable=False)
    vehicletype = db.Column(db.String(35), nullable=False)
    vehiclecategory = db.Column(db.String(35), nullable=True)
    vehiclemodel = db.Column(db.String(50), nullable=False)
    pickupdate = db.Column(db.Date, nullable=False)
    dropoffdate = db.Column(db.Date, nullable=False)
    pickuptime = db.Column(db.Time, nullable=True)
    dropofftime = db.Column(db.Time, nullable=True)
    place= db.Column(db.String(15), nullable=False)
    with_driver = db.Column(db.String(5), nullable=True, default=False)
    licenseno= db.Column(db.String(25), nullable=True)
    paymentmethod = db.Column(db.String(20), nullable=False)
    Additionalnotes= db.Column(db.Text, nullable=True)
    vehicle_cost = db.Column(db.Integer, nullable=False)
    driver_cost = db.Column(db.Integer, nullable=True)
    total_cost = db.Column(db.Integer, nullable=False)
    status= db.Column(db.String(15),nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now(pytz.utc), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey('drivers.id'), nullable=True) 
    
    user = db.relationship('User', backref=db.backref('booking', lazy=True))
    driver = db.relationship('Driver', backref=db.backref('bookings', lazy=True))
    

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    id = db.Column(db.Integer, primary_key=True)
    vehicle_category=db.Column(db.String(50),nullable=True)
    model=db.Column(db.String(50),nullable=False)
    type=db.Column(db.String(50),nullable=False)
    status=db.Column(db.String(20),default='Available',nullable=False)
    licenseplate = db.Column(db.String(25), unique=True, nullable=False)
    color=db.Column(db.String(20), nullable=False)
    year= db.Column(db.Integer, nullable=False)
    features=db.Column(db.Text, nullable=False)
    fueltype= db.Column(db.String(50), nullable=False)
    priceperday=db.Column(db.Integer, nullable=False)
    seats=db.Column(db.Integer, nullable=False)
    
class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now(pytz.utc), nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    
    
class SupportMessage(db.Model):
    __tablename__ = 'supportmessages'
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Open', nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now(pytz.utc), nullable=False)
    
    user = db.relationship('User', backref=db.backref('supportmessages', lazy=True))
    
class ContactMessage(db.Model):
    __tablename__ = 'contactmessages'
    id = db.Column(db.Integer,primary_key=True)
    name= db.Column(db.String(20),nullable=False)
    company_name= db.Column(db.String(20),nullable=True)
    email= db.Column(db.String(50),nullable=False)
    phone_no= db.Column(db.String(10),nullable=False)
    message=db.Column(db.Text,nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now(pytz.utc), nullable=False)
    
class Setting(db.Model):
    __tablename__ = 'settings'
    key = db.Column(db.String(100), primary_key=True)
    value = db.Column(db.Text, nullable=False)
    description = db.Column(db.String(255), nullable=True)

class Payments(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now(pytz.utc), nullable=False)
    vehicle_cost = db.Column(db.Integer, nullable=False)
    driver_cost = db.Column(db.Integer, nullable=True)
    amount = db.Column(db.Integer, nullable=False)

    booking = db.relationship('Booking', backref=db.backref('payments', lazy=True))

def update_payment_status_from_bookings():
    try:
        bookings = Booking.query.all()
        for booking in bookings:
            # Check if a payment entry already exists for this booking
            payment = Payments.query.filter_by(booking_id=booking.id).first()

            # Determine the new payment status based on booking status
            new_status = ""
            if booking.status == "Active":
                new_status = "Processing"
            elif booking.status == "Completed":
                new_status = "Completed"
            elif booking.status == "Cancelled":
                new_status = "Blocked"
            elif booking.status == "Upcoming":
                new_status = "Pending"
            
            # If payment entry doesn't exist, create a new one
            if not payment:
                payment = Payments(
                    booking_id=booking.id,
                    status=new_status,
                    vehicle_cost=booking.vehicle_cost,
                    driver_cost=booking.driver_cost,
                    amount=booking.total_cost
                )
                db.session.add(payment)
            else:
                # If it exists, update the status if it has changed
                if payment.status != new_status:
                    payment.status = new_status
            
        db.session.commit()
        print("Payment statuses updated successfully.")

    except Exception as e:
        db.session.rollback()
        print(f"An error occurred: {e}")


# New helper function to check driver availability with time-based logic
def is_driver_available(driver_id, new_pickup_date, new_dropoff_date, new_pickup_time_str, new_dropoff_time_str):
    driver = Driver.query.get(driver_id)
    if not driver:
        return False, "Driver not found."

    active_bookings = Booking.query.filter(
        (Booking.driver_id == driver_id) &
        (Booking.status.in_(['Upcoming', 'Active']))
    ).all()

    # Create datetime objects for the new booking
    try:
        if new_pickup_time_str and new_dropoff_time_str:
            new_pickup_datetime = datetime.combine(new_pickup_date, datetime.strptime(new_pickup_time_str, "%H:%M").time())
            new_dropoff_datetime = datetime.combine(new_dropoff_date, datetime.strptime(new_dropoff_time_str, "%H:%M").time())
        else:
            # Handle full-day bookings (no time specified)
            new_pickup_datetime = datetime.combine(new_pickup_date, time.min)
            new_dropoff_datetime = datetime.combine(new_dropoff_date, time.max)
    except (ValueError, TypeError) as e:
        return False, f"Invalid date or time format for new booking: {e}"

    # Iterate through existing bookings and check for conflicts
    for current_booking in active_bookings:
        try:
            # Combine date and time for existing booking
            current_pickup_datetime = datetime.combine(current_booking.pickupdate, current_booking.pickuptime or time.min)
            current_dropoff_datetime = datetime.combine(current_booking.dropoffdate, current_booking.dropofftime or time.max)
        except (ValueError, TypeError):
            continue  # Skip corrupted bookings

        # Check for date and time overlap
        # Conflict if the new booking starts before the current one ends AND
        # the new booking ends after the current one starts.
        if (new_pickup_datetime < current_dropoff_datetime) and (new_dropoff_datetime > current_pickup_datetime):
            return False, f"Driver is busy. Conflict with existing booking from {current_pickup_datetime.strftime('%Y-%m-%d %H:%M')} to {current_dropoff_datetime.strftime('%Y-%m-%d %H:%M')}"

    return True, "Driver is available."



# Function to add a notification
def add_notification(user_id, message):
    try:
        timestamp=datetime.now()
        new_notification = Notification(userid=user_id, message=message,timestamp=timestamp)
        db.session.add(new_notification)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error adding notification: {e}")
        
# New helper function to fetch price dynamically from the database
def get_vehicle_price(vehicle_type, vehicle_category, vehicle_model):
    # The vehicle_category filter is conditional, as it might be None
    query = Vehicle.query.filter_by(type=vehicle_type,model=vehicle_model)

    if vehicle_category:
        query = query.filter_by(vehicle_category=vehicle_category)

    vehicle = query.first()
    
    if vehicle:
        return vehicle.priceperday
    else:
        return None

def get_total_vehicles():
    total_vehicles_count=Vehicle.query.count()
    return total_vehicles_count

def get_active_rentals():
    active_rentals_count=Booking.query.filter_by(status='Active').count()
    return active_rentals_count

def get_upcoming_bookings():
    utc_tz = pytz.utc
    now = datetime.now(utc_tz).date()

    upcoming_bookings_count = Booking.query.filter(
        Booking.status == 'Upcoming',
        Booking.pickupdate >= now
    ).count()
    return upcoming_bookings_count
    
def get_total_revenue():
    update_payment_status_from_bookings()
    total_revenue_earned = db.session.query(
        db.func.sum(Payments.amount)
    ).filter(
        Payments.status == 'Completed'
    ).scalar() or 0
    return total_revenue_earned

def get_recent_activities(limit=7):
    activities = []

    # Get all support messages
    support_messages = SupportMessage.query.order_by(SupportMessage.timestamp.desc()).limit(limit).all()
    for msg in support_messages:
        activities.append({
            'id': f"SUP{msg.id:04d}",
            'type': 'Support Message',
            'description': f"New message from user '{msg.user.fullName}' regarding '{msg.subject}'",
            'timestamp': msg.timestamp,
            'status': msg.status
        })

    # Get all contact messages
    contact_messages = ContactMessage.query.order_by(ContactMessage.timestamp.desc()).limit(limit).all()
    for msg in contact_messages:
        activities.append({
            'id': f"CON{msg.id:04d}",
            'type': 'Contact Message',
            'description': f"New message from '{msg.name}'",
            'timestamp': msg.timestamp,
            'status': 'Open'
        })

    # Get all user registrations (assuming 'id' is a good proxy for registration date)
    new_users = User.query.order_by(User.id.desc()).limit(limit).all()
    for user in new_users:
        activities.append({
            'id': f"USR{user.id:04d}",
            'type': 'User Registration',
            'description': f"New user '{user.fullName}' has registered.",
            'timestamp': user.timestamp,
            'status': 'Resolved'
        })
    
    # Get all booking cancellations
    bookings = Booking.query.filter(Booking.status !='Completed').order_by(Booking.timestamp.desc()).limit(limit).all()
    for booking in bookings:
        activities.append({
            'id': f"BOK{booking.id:04d}",
            'type': 'Recent Bookings',
            'description': f"Booking for {booking.vehiclemodel} by {booking.fullName}.",
            'timestamp': booking.timestamp,
            'status':booking.status
        })
        
    # Sort all activities by timestamp in descending order
    activities.sort(key=lambda x: x['timestamp'], reverse=True)

    return activities[:limit]     

def update_booking_and_vehicle_statuses():
    utc_tz = pytz.utc
    now = datetime.now(utc_tz)

    print("Starting database status update...")

    try:
        # --- 1. Update Booking Statuses ---
        # Find bookings that are 'Upcoming' but should now be 'Active'
        active_candidates = Booking.query.filter(
            Booking.status == 'Upcoming',
            Booking.pickupdate <= now.date()  # More robust date comparison
        ).all()

        for booking in active_candidates:
            # Add a check to prevent activating manually cancelled bookings
            if booking.status != 'Cancelled':
                booking.status = 'Active'
                db.session.add(booking)
                print(f"Booking ID {booking.id} status updated to 'Active'.")

        # Find bookings that are 'Active' but should now be 'Completed'
        completed_candidates = Booking.query.filter(
            Booking.status == 'Active',
            Booking.dropoffdate < now.date()
        ).all()

        for booking in completed_candidates:
            booking.status = 'Completed'
            db.session.add(booking)
            print(f"Booking ID {booking.id} status updated to 'Completed'.")

        # --- 2. Update Vehicle and Driver Statuses ---
        vehicle_status_updates = {}
        active_driver_ids = set()
        reserved_driver_ids = set()

        all_vehicles = Vehicle.query.all()
        for vehicle in all_vehicles:
            # Exclude 'Cancelled' bookings from this check
            latest_booking = Booking.query.filter(
                (Booking.vehiclemodel == vehicle.model) &
                (Booking.vehicletype == vehicle.type) &
                (Booking.vehiclecategory == vehicle.vehicle_category) &
                (Booking.status.in_(['Active', 'Upcoming']))
            ).order_by(Booking.pickupdate.desc()).first()

            if latest_booking:
                if latest_booking.status == 'Active':
                    vehicle_status_updates[vehicle.id] = 'Booked'
                    if latest_booking.driver_id:
                        active_driver_ids.add(latest_booking.driver_id)
                elif latest_booking.status == 'Upcoming':
                    vehicle_status_updates[vehicle.id] = 'Reserved'
                    if latest_booking.driver_id:
                        reserved_driver_ids.add(latest_booking.driver_id)
            else:
                vehicle_status_updates[vehicle.id] = 'Available'

        for vehicle_id, new_status in vehicle_status_updates.items():
            Vehicle.query.filter_by(id=vehicle_id).update({'status': new_status})

        # --- 3. Update Driver Statuses ---
        Driver.query.filter(~Driver.id.in_(active_driver_ids.union(reserved_driver_ids))).update({'status': 'Available'}, synchronize_session=False)

        if active_driver_ids:
            Driver.query.filter(Driver.id.in_(active_driver_ids)).update({'status': 'Booked'}, synchronize_session=False)

        if reserved_driver_ids:
            Driver.query.filter(Driver.id.in_(reserved_driver_ids)).filter(Driver.status != 'Booked').update({'status': 'Reserved'}, synchronize_session=False)

        db.session.commit()
        print("Database statuses updated successfully.")

    except Exception as e:
        db.session.rollback()
        print(f"An error occurred during status update: {e}")

            
@app.after_request
def add_security_headers(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response
    
@app.route('/')
def home():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("home.html", user=user)
    return render_template("home.html")

@app.route('/login')
def login():
    if 'logged_in' in session:
        flash('You are already logged in.', 'info')
        return redirect(url_for('checkdashboard'))
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def login_user():
    username = request.form.get('username')
    password = request.form.get('password')

    user = User.query.filter_by(username=username).first()

    if user and check_password_hash(user.password, password):
        session['logged_in'] = True
        session['username'] = user.username
        flash('Login successful!', 'success')
        add_notification(user.id, f"Welcome back, {user.fullName}! Your login was successful.")
        return redirect(url_for('checkdashboard'))
    else:
        flash('Invalid username or password.', 'error')
        return redirect(url_for('login'))

@app.route('/check_connection')
def check_connection():
    try:
        db.session.execute(text(" SELECT * FROM users "))
        return "MYSQL CONNECTION Successful"
    except Exception as e:
        return f"Connection failed: {str(e)}"


@app.route('/register')
def register():
    return render_template("register.html")

@app.route('/register', methods=['POST'])
def register_user():
    if request.method == 'POST':
        try:
            fullName = request.form['fullName']
            username = request.form['username']
            phone = request.form['phone']
            licenseno = request.form['licenseno']
            email = request.form['email']
            password = request.form['password']

            # Build the query conditions dynamically
            conditions = [(User.username == username) | (User.email == email) | (User.phone == phone)]
            
            # Add the license number condition ONLY if a license number was provided
            if licenseno:
                conditions.append(User.licenseno == licenseno)
            
            # Combine all conditions with OR
            from sqlalchemy import or_
            existing_user = User.query.filter(or_(*conditions)).first()

            if existing_user:
                # Check which specific field caused the conflict
                if existing_user.username == username:
                    flash('Username already exists. Please choose a different one.', 'error')
                elif existing_user.email == email:
                    flash('Email already exists. Please choose a different one.', 'error')
                elif existing_user.phone == phone:
                    flash('Phone number already exists. Please choose a different one.', 'error')
                elif licenseno and existing_user.licenseno == licenseno:
                    flash('License number already exists. Please choose a different one.', 'error')
                
                return redirect(url_for('register'))

            else:
                # CRITICAL SECURITY STEP: Hash the password before saving it
                hashed_password = generate_password_hash(password)
                
                # Create a new User object with the hashed password
                new_user = User(
                    fullName=fullName,
                    username=username,
                    phone=phone,
                    licenseno=licenseno if licenseno else None,  # Save as None if empty
                    email=email,
                    password=hashed_password,
                    timestamp=datetime.now(),
                    status='Active'
                )
                
                db.session.add(new_user)
                db.session.commit()
                
                flash('Registration successful! You will be redirected to the login page.', 'success')
                return render_template("login.html")

        except Exception as e:
            db.session.rollback()  # Rollback the session if an error occurs
            flash(f'An error occurred while saving data: {str(e)}', 'error')
            return render_template("register.html")

@app.route('/forget')
def forget():
    return render_template("forget.html")

@app.route('/vehicles')
def vehicles():
    user = None
    vehicle_types = db.session.query(Vehicle.type).distinct().all()
    types = [item[0] for item in vehicle_types]
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("vehicles.html",user=user,vehicle_types=types)

    return render_template("vehicles.html", vehicle_types=types)


@app.route('/vehicles/<string:vehicle_type>')
def more_info(vehicle_type):
    # Query all vehicles of the given type.
    vehicles = Vehicle.query.filter_by(type=vehicle_type,status='Available').all()

    categorized_vehicles = {}
    
    # Iterate through vehicles to group them by category.
    for vehicle in vehicles:
        category = vehicle.vehicle_category
        # Only process vehicles that have a category.
        if category:
            if category not in categorized_vehicles:
                categorized_vehicles[category] = []
            categorized_vehicles[category].append(vehicle)

    # Pass both categorized and un-categorized lists to the template.
    # The template's logic will decide which one to render.
    return render_template(
        "more-info-vehicles.html",
        vehicle_type=vehicle_type,
        vehicles=vehicles,
        categorized_vehicles=categorized_vehicles
    )




@app.route('/about')
def about():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("about.html",user=user)
    return render_template("about.html")

@app.route('/contact')
def contact():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("contact.html",user=user)
    return render_template("contact.html")




# Assuming your app and route are defined
@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    try:
        update_booking_and_vehicle_statuses()
        # Server-side validation
        name = request.form.get('name')
        company_name = request.form.get('companyname')
        email = request.form.get('email')
        phone_no = request.form.get('phone')
        message = request.form.get('message')
        policy_agreed = request.form.get('policy')

        # 1. Check for required fields
        if not all([name, email, phone_no, message, policy_agreed]):
            flash("Please fill in all required fields and accept the privacy policy.", 'error')
            return redirect(url_for('contact'))

        # 2. Validate data format
        # Check name length and content (optional, but good practice)
        if not 1 <= len(name) <= 20 or not name.replace(' ', '').isalpha():
            flash("Invalid name. Must be 1-20 letters.", 'error')
            return redirect(url_for('contact'))

        # Validate company name length
        if company_name and len(company_name) > 20:
            flash("Company name is too long.", 'error')
            return redirect(url_for('contact'))
            
        # Validate email format
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, email):
            flash("Please enter a valid email address.", 'error')
            return redirect(url_for('contact'))

        # Validate phone number format (10 digits)
        phone_regex = r"^\d{10}$"
        if not re.match(phone_regex, phone_no):
            flash("Please enter a 10-digit phone number.", 'error')
            return redirect(url_for('contact'))

        # Sanitize message to prevent XSS attacks
        # It's a good practice to escape or strip HTML from messages
        from html import escape
        sanitized_message = escape(message)

        # Create and save the new contact message object
        new_contactmessage = ContactMessage(
            name=name,
            company_name=company_name,
            email=email,
            phone_no=phone_no,
            message=sanitized_message,
            timestamp=datetime.now()
        )

        db.session.add(new_contactmessage)
        db.session.commit()

        flash_message = "Message sent successfully!"
        
        # Check if the user is logged in before trying to add a notification
        if 'username' in session:
            user = User.query.filter_by(username=session['username']).first()
            if user:
                notification_message = "Your message has been received successfully. We will contact you shortly."
                add_notification(user.id, notification_message)
        
        flash(flash_message, 'success')
        return redirect(url_for('contact'))

    except Exception as e:
        db.session.rollback()
        flash(f'An unexpected error occurred. Please try again later.', 'error')
        # Log the actual error for debugging
        print(f"Error during contact form submission: {str(e)}")
        return redirect(url_for('contact'))        
        
    

@app.route('/services')
def services():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("services.html",user=user)
    return render_template("services.html")

@app.route('/policy')
def policy():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("policy.html",user=user)
    return render_template("policy.html")

@app.route('/terms')
def terms():
    user = None
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("terms.html",user=user)
    return render_template("terms.html")



@app.route('/booking')
def booking():
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        
        available_vehicles = Vehicle.query.filter_by(status='Available').all()
        
        # FIX: Normalize vehicle types to prevent duplicates
        categorized_vehicles = {}
        for vehicle in available_vehicles:
            # Normalize the vehicle type to lowercase for consistent grouping
            normalized_type = vehicle.type.capitalize() # Or .lower()
            
            if normalized_type not in categorized_vehicles:
                categorized_vehicles[normalized_type] = []
            
            # Create a dictionary for each vehicle instance
            vehicle_data = {
                'id': vehicle.id,
                'model': vehicle.model,
                'type': vehicle.type,
                'vehicle_category': vehicle.vehicle_category,
                'priceperday': vehicle.priceperday,
                'status': vehicle.status,
            }
            categorized_vehicles[normalized_type].append(vehicle_data)

        return render_template(
            "booking.html",
            user=user,
            vehicle_type=request.args.get('vehicle_type'),
            vehicle_category=request.args.get('vehicle_category'),
            vehicle_model=request.args.get('vehicle_model'),
            vehicles=categorized_vehicles,
        )
    else:
        flash('You must be logged in to book a vehicle.', 'error')
        return redirect(url_for('login'))

@app.route('/submit_booking', methods=['POST'])
def submit_booking():
    if 'logged_in' not in session:
        flash('You must be logged in to book a vehicle.', 'error')
        return redirect(url_for('login'))
    
    # CRITICAL FIX: Update all statuses before attempting to find an available driver.
    update_booking_and_vehicle_statuses()

    try:
        # Dynamically retrieve vehicle details from the new form fields
        vehicle_type = request.form['mainVehicleType']
        vehicle_category = request.form.get('vehicleCategory')
        vehicle_model_name = request.form['vehicleModel']
        
        # Find the specific vehicle from the database based on dynamic fields
        vehicle_instance = Vehicle.query.filter_by(
            model=vehicle_model_name,
            type=vehicle_type,
            vehicle_category=vehicle_category
        ).first()

        # Check if the selected vehicle exists and is available
        if not vehicle_instance or vehicle_instance.status != 'Available':
            flash("The selected vehicle is currently unavailable or does not exist.", "error")
            # Redirect back to booking page, passing the user's choices so the form can be repopulated
            return redirect(url_for('booking', 
                                    vehicle_type=vehicle_type,
                                    vehicle_category=vehicle_category,
                                    vehicle_model=vehicle_model_name))

        # Fetch other booking details
        fullName = request.form['fullName']
        phone = request.form['contactNumber']
        pickupdate_str = request.form['pickupDate']
        dropoffdate_str = request.form['dropoffDate']
        pickuptime_str = request.form.get('pickupTime')
        dropofftime_str = request.form.get('dropoffTime')
        place = request.form['placeSelect']
        with_driver = request.form['driverOption'] == 'with-driver'
        paymentmethod = request.form['paymentMethod']
        Additionalnotes = request.form.get('notes', '')

        # Fetch the user and license number
        user = User.query.filter_by(username=session['username']).first()
        licenseno = request.form.get('licenseNumber') if not with_driver else ""

        # Convert date strings to Python date objects
        pickupdate = date.fromisoformat(pickupdate_str)
        dropoffdate = date.fromisoformat(dropoffdate_str)
        
        # Validate dates
        if dropoffdate < pickupdate:
            flash('Drop-off date cannot be before the pick-up date.', 'error')
            return redirect(url_for('booking'))
        
        # Calculate the duration and costs
        duration_days = (dropoffdate - pickupdate).days + 1
        
        price_per_day = vehicle_instance.priceperday
        if price_per_day is None:
            flash("Selected vehicle has no price defined.", "error")
            return redirect(url_for('booking'))
        
        total_vehicle_cost = duration_days * price_per_day
        
        driver_cost = 0  
        assigned_driver_id = None
        
        # --- START: Updated logic for dynamic driver assignment based on the new is_driver_available function ---
        if with_driver:
            # Find a driver who is marked as 'Available', 'Booked', or 'Upcoming' in the database
            available_drivers = Driver.query.filter(
                or_(
                    Driver.status == 'Available',
                    Driver.status == 'Booked',
                    Driver.status == 'Upcoming'
                )
            ).all()
            found_driver = None
            for driver_candidate in available_drivers:
                # Pass the raw form data to the helper function
                is_available, message = is_driver_available(driver_candidate.id, pickupdate, dropoffdate, pickuptime_str, dropofftime_str)
                if is_available:
                    found_driver = driver_candidate
                    break
            
            if found_driver:
                assigned_driver = found_driver
                assigned_driver.status = 'Booked'
                db.session.add(assigned_driver)
                assigned_driver_id = assigned_driver.id
                driver_cost = (800 if place == 'inside' else 1500) * duration_days
            else:
                flash(message, "error") # Use the message from the helper function
                return redirect(url_for('booking'))
        # --- END: Updated logic for dynamic driver assignment ---

        # Convert time strings to Python objects for database storage
        pickuptime = datetime.strptime(pickuptime_str, "%H:%M").time() if pickuptime_str else None
        dropofftime = datetime.strptime(dropofftime_str, "%H:%M").time() if dropofftime_str else None

        total_cost = total_vehicle_cost + driver_cost

        # Update the vehicle status and create the new booking record
        vehicle_instance.status = 'Booked'
        new_booking = Booking(
            user_id=user.id,
            fullName=fullName,
            phoneno=phone,
            vehicletype=vehicle_type,
            vehiclecategory=vehicle_category,
            vehiclemodel=vehicle_model_name,
            pickupdate=pickupdate,
            dropoffdate=dropoffdate,
            pickuptime=pickuptime,
            dropofftime=dropofftime,
            place=place,
            with_driver='True' if with_driver else 'False',
            licenseno=licenseno,
            paymentmethod=paymentmethod,
            Additionalnotes=Additionalnotes,
            vehicle_cost=total_vehicle_cost,
            driver_cost=driver_cost,
            total_cost=total_cost,
            status='Upcoming',
            timestamp=datetime.now(),
            driver_id=assigned_driver_id # Assign the driver ID here
        )

        db.session.add(new_booking)
        db.session.commit()
        
        # Add notification and flash messages
        if with_driver:
            notification_message = f"Your booking for a {vehicle_model_name} has been successfully submitted! A driver has been assigned.The vehicle cost is Rs. {total_vehicle_cost}, the driver charge is Rs. {driver_cost}, and the grand total is Rs. {total_cost}."
            flash_message = f'Booking successful! A driver has been assigned. Total vehicle cost is Rs. {total_vehicle_cost} and driver charge is Rs. {driver_cost}. Grand total is Rs. {total_cost}.'
        else:
            notification_message = f"Your booking for a {vehicle_model_name} has been successfully submitted for a total cost of Rs. {total_cost}!"
            flash_message = f'Booking successful! Total cost is Rs. {total_cost}.'

        add_notification(user.id, notification_message)
        flash(flash_message, 'success')
        return redirect(url_for('mybookings'))

    except Exception as e:
        db.session.rollback()
        print(f"Error submitting booking: {e}")
        flash('An unexpected error occurred during booking. Please try again.', 'error')
        return redirect(url_for('booking'))




    
@app.route('/userdashboard')
def checkdashboard():
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.pickupdate.desc()).all()

        # Initialize counters
        active_bookings = 0
        upcoming_bookings = 0
        past_bookings = 0
        total_spent = 0
        today = date.today()

        for booking in bookings:
            # First, check if the booking is cancelled. This is a fixed status.
            if booking.status == 'Cancelled':
                continue
            # If not cancelled, apply the date-based logic.
            elif booking.pickupdate <= today <= booking.dropoffdate:
                booking.status = 'Active'
            elif booking.pickupdate > today:
                booking.status = 'Upcoming'
            else: # booking.dropoffdate < today
                booking.status = 'Completed'

        # Recalculate counts and total spent after updating all statuses
        for booking in bookings:
            if booking.status == 'Active':
                active_bookings += 1
            elif booking.status == 'Upcoming':
                upcoming_bookings += 1
            elif booking.status == 'Completed':
                past_bookings += 1
                total_spent += booking.total_cost
            
        db.session.commit()

        stats = {
            'active_bookings': active_bookings,
            'upcoming_bookings': upcoming_bookings,
            'past_bookings': past_bookings,
            'total_spent': total_spent
        }
        
        return render_template("userdashboard.html", user=user, bookings=bookings, stats=stats)
    else:
        flash('Please log in to view the dashboard.', 'error')
        return redirect(url_for('login'))




@app.route('/my-payments')
def my_payments():
    if 'logged_in' not in session:
        flash('Please log in to view your payments.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.filter_by(username=session['username']).first()
    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('login'))
    
    # Join Payments with Bookings to filter by the current user's ID
    
    user_payments = Payments.query.join(Booking).filter(Booking.user_id == user.id).order_by(Payments.timestamp.desc()).all()
    return render_template('my-payments.html', user=user, payments=user_payments)

@app.route('/my-payments/view-invoice/<int:payment_id>')
def view_invoice(payment_id):
    """
    Renders the invoice for a specific payment.
    A security check ensures the user can only view their own invoices.
    """
    if 'logged_in' not in session:
        flash('Please log in to view the invoice.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.filter_by(username=session['username']).first()
    payment = Payments.query.filter_by(id=payment_id).first()
    
    # Ensure the payment exists and belongs to the current user
     
    if not payment or payment.booking.user_id != user.id:
        flash('Invoice not found or you do not have permission to view it.', 'error')
        return redirect(url_for('my_payments'))
    
    return render_template('invoice.html', payment=payment, booking=payment.booking, user=user)


@app.route('/my-bookings')
def mybookings():
    if 'logged_in' not in session:
        flash('Please log in to view your bookings.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.filter_by(username=session['username']).first()
    
    # Re-fetch bookings to reflect any changes made by the function
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.pickupdate.desc()).all()
    
    return render_template("my-bookings.html", user=user, bookings=bookings, current_date=date.today())

@app.route('/my-bookings/complete/<int:booking_id>', methods=['POST'])
def complete_booking(booking_id):
    # ... (rest of your code)

    try:
        # Build the filter criteria dynamically to handle null vehicle_category
        filters = {
            'model': booking.vehiclemodel,
            'type': booking.vehicletype  # FIX: Change 'vehicle_type' to 'type'
        }

        if booking.vehicle_category:
            filters['vehicle_category'] = booking.vehicle_category

        # Find the specific vehicle from the single Vehicle table
        vehicle = Vehicle.query.filter_by(**filters).first()

        if vehicle:
            # Update the vehicle status and the booking status
            vehicle.status = 'Available'
            booking.status = 'Completed'
            db.session.commit()
            
            # ... (rest of the success logic)
        else:
            flash(f'The vehicle was not found with the provided details.', 'error')

    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {e}', 'error')

    return redirect(url_for('mybookings'))

    
@app.route('/my-bookings/view/<int:booking_id>')
def view_booking_details(booking_id):
    if 'logged_in' not in session:
        flash('Please log in to view your bookings.', 'error')
        return redirect(url_for('login'))

    user = User.query.filter_by(username=session['username']).first()
    booking = Booking.query.filter_by(id=booking_id, user_id=user.id).first()
    
    if not booking:
        flash('Booking not found or you do not have permission to view it.', 'error')
        return redirect(url_for('mybookings'))

    return render_template("view-bookings.html", user=user, booking=booking)

@app.route('/my-bookings/edit/<int:booking_id>', methods=['GET', 'POST'])
def edit_booking(booking_id):
    if 'logged_in' not in session:
        flash('Please log in to edit your bookings.', 'error')
        return redirect(url_for('login'))

    user = User.query.filter_by(username=session['username']).first()
    booking = Booking.query.filter_by(id=booking_id, user_id=user.id).first()

    if not booking:
        flash('Booking not found or you do not have permission to edit it.', 'error')
        return redirect(url_for('mybookings'))

    today = date.today()
    if booking.pickupdate < today:
        flash('This booking cannot be edited as the rental period has already begun.', 'error')
        return redirect(url_for('mybookings'))

    if request.method == 'POST':
        try:
            booking.pickupdate = date.fromisoformat(request.form['pickupDate'])
            booking.dropoffdate = date.fromisoformat(request.form['dropoffDate'])
            booking.pickuptime = datetime.strptime(request.form['pickupTime'], "%H:%M").time() if request.form['pickupTime'] else None
            booking.dropofftime = datetime.strptime(request.form['dropoffTime'], "%H:%M").time() if request.form['dropoffTime'] else None
            booking.Additionalnotes = request.form.get('notes', '')

            duration_days = (booking.dropoffdate - booking.pickupdate).days + 1
            if duration_days <= 0:
                flash('Drop-off date must be after or the same as the pick-up date.', 'error')
                return redirect(url_for('edit_booking', booking_id=booking.id))
            
            price_per_day = get_vehicle_price(booking.vehicletype, booking.vehiclecategory, booking.vehiclemodel)
            total_vehicle_cost = duration_days * price_per_day

            driver_cost = 0
            if booking.with_driver:
                driver_cost = (800 if booking.place == 'Inside Valley' else 1500) * duration_days
            
            booking.vehicle_cost = total_vehicle_cost
            booking.driver_cost = driver_cost
            booking.total_cost = total_vehicle_cost + driver_cost

            db.session.commit()
            add_notification(user.id, f"Your booking (ID: {booking.id}) has been updated successfully. New total cost is Rs. {booking.total_cost}.")
            flash('Booking updated successfully!', 'success')
            return redirect(url_for('mybookings'))

        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'error')
            return redirect(url_for('edit_booking', booking_id=booking.id,booking=booking))
    
    return render_template("edit-booking.html", user=user, booking=booking,booking_id=booking_id)

@app.route('/my-bookings/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'logged_in' not in session:
        flash('Please log in to cancel your bookings.', 'error')
        return redirect(url_for('login'))
        
    user = User.query.filter_by(username=session['username']).first()
    booking = Booking.query.filter_by(id=booking_id, user_id=user.id).first()

    if not booking:
        flash('Booking not found or you do not have permission to cancel it.', 'error')
        return redirect(url_for('mybookings'))
    
    today = date.today()
    if booking.pickupdate < today:
        flash('Cannot cancel a booking that has already started.', 'error')
        return redirect(url_for('mybookings'))

    try:
        # Refactored to use the unified Vehicle table
        filters = {
            'model': booking.vehiclemodel,
            'type': booking.vehicletype  
        }
        
        # Check if vehicle_category exists and add it to the filter
        if booking.vehiclecategory:
            filters['vehicle_category'] = booking.vehiclecategory

        vehicle = Vehicle.query.filter_by(**filters).first()

        if vehicle:
            vehicle.status = 'Available'
        else:
            flash("Vehicle not found. Please contact support.", "warning")
            return redirect(url_for('helpsupport'))
            
        booking.status = 'Cancelled'
        
        if booking.driver_id:
            driver = Driver.query.get(booking.driver_id)
            if driver:
                driver.status = 'Available'
                db.session.add(driver)

        db.session.commit()

        add_notification(user.id, f"Your booking (ID: {booking.id}) for a {booking.vehiclemodel} has been successfully cancelled.")
        flash('Booking cancelled successfully.', 'success')
        return redirect(url_for('mybookings'))
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while cancelling the booking: {str(e)}', 'error')
        return redirect(url_for('mybookings'))

@app.route('/help-support', methods=['GET', 'POST'])
def helpsupport():
    if 'logged_in' not in session:
        flash('Please log in to get help & support.', 'error')
        return redirect(url_for('login'))
        
    user = User.query.filter_by(username=session['username']).first()

    if request.method == 'POST':
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        if not subject or not message:
            flash('Subject and message are required.', 'error')
            return redirect(url_for('helpsupport'))
            
        try:
            new_ticket = SupportMessage(userid=user.id, subject=subject, message=message,timestamp=datetime.now())
            db.session.add(new_ticket)
            db.session.commit()
            
            flash('Your support ticket has been submitted. We will get back to you soon!', 'success')
            return redirect(url_for('my_tickets'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred while submitting your ticket: {str(e)}', 'error')
            return redirect(url_for('helpsupport'))
    
    return render_template("help-support.html", user=user)
    
@app.route('/my-tickets')
def my_tickets():
    
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        tickets = SupportMessage.query.filter_by(userid=user.id).order_by(SupportMessage.timestamp.desc()).all()
        return render_template("my-tickets.html", user=user, tickets=tickets)
    else:
        flash('Please log in to view your support tickets.', 'error')
        return redirect(url_for('login'))

@app.route('/payment-methods')
def payments():
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("payment-methods.html",user=user)
    else:
        flash('Please log in to view payment methods.', 'error')
        return redirect(url_for('login'))

@app.route('/notifications')
def notifications():
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        notifications = Notification.query.filter_by(userid=user.id).order_by(Notification.timestamp.desc()).all()
        return render_template("notifications.html", user=user, notifications=notifications)
    else:
        flash('Please log in to view notifications.', 'error')
        return redirect(url_for('login'))
    
@app.route('/profile-settings')
def profilesettings():
    if 'logged_in' in session:
        user = User.query.filter_by(username=session['username']).first()
        return render_template("profile-settings.html",user=user)
    else:
        flash('Please log in to view your profile-settings.', 'error')
        return redirect(url_for('login'))

@app.route('/get-user-profile', methods=['GET'])
def get_user_profile():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    user = User.query.filter_by(username=session['username']).first()
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
        
    return jsonify({
        'success': True,
        'fullName': user.fullName,
        'phone': user.phone,
        'email': user.email,
    })

@app.route('/update-profile', methods=['POST'])
def update_profile():
    if 'logged_in' not in session:
        flash('Please log in to update your profile.', 'error')
        return redirect(url_for('login'))
    else:
        current_user = User.query.filter_by(username=session['username']).first()
        if not current_user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
    data = request.get_json()
    new_full_name = data.get('fullName')
    new_phone = data.get('phone')
    user = User.query.get(current_user.id)
    if user:
        user.fullName = new_full_name
        user.phone = new_phone
        db.session.commit()
        return jsonify({
            "success": True,
            "message": "Profile updated successfully.",
            "user": {
                "fullName": user.fullName,
                "phone": user.phone,
                "email": user.email
            }
        })
    return jsonify({"success": False, "message": "User not found."})

@app.route('/change-password', methods=['POST'])
def change_password():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.json
    current_password = data.get('currentPassword')
    new_password = data.get('newPassword')
    
    user = User.query.filter_by(username=session['username']).first()
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404

    if not check_password_hash(user.password, current_password):
        return jsonify({'success': False, 'message': 'Incorrect current password'}), 400
    
    try:
        user.password = generate_password_hash(new_password)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Password changed successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error changing password: {str(e)}'}), 500

@app.route('/deactivate-account', methods=['POST'])
def deactivate_account():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401

    session.clear()
    return jsonify({'success': True, 'message': 'Account deactivated. Redirecting to login...'})

@app.route('/delete-account', methods=['POST'])
def delete_account():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    user = User.query.filter_by(username=session['username']).first()
    if not user:
        session.clear() # User not found, just clear session and return
        return jsonify({'success': False, 'message': 'User not found'}), 404
        
    try:
        db.session.delete(user)
        db.session.commit()
        session.clear()
        return jsonify({'success': True, 'message': 'Account deleted successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error deleting account: {str(e)}'}), 500

@app.route('/logout')
def logout():
    user = User.query.filter_by(username=session['username']).first()
    add_notification(user.id,'Logged out successfully!')
    session.pop('logged_in')
    session.pop('username')
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/adminlogin')
def admin_login():
    if 'admin_logged_in' in session:
        admin=Admin.query.filter_by(accountid=session['accountid']).first()
        flash(f"You are already logged in {admin.accountid}")
        return redirect (url_for('admin_dashboard'))
        
    return render_template ("adminlogin.html")

@app.route('/adminlogin', methods=['POST'])
def login_admin():
    accountid = request.form.get('Account')
    key = request.form.get('Key')

    admin = Admin.query.filter_by(accountid=accountid).first()

    if admin and key==admin.passcode:
        session['admin_logged_in'] = True
        session['accountid'] = accountid
        flash('Login successful!', 'success')
        add_notification(admin.accountid, f"Welcome back, {admin.fullName}! Your login was successful.")
        return redirect(url_for('admin_dashboard'))
    else:
        flash('Invalid accountid or passcode.', 'error')
        return redirect(url_for('admin_login'))

@app.route('/admindashboard')
def admin_dashboard():
    if 'admin_logged_in' in session:
        total_vehicles=get_total_vehicles()
        active_rentals=get_active_rentals()
        upcoming_bookings=get_upcoming_bookings()
        total_revenue=get_total_revenue()
        admin_data= Admin.query.filter_by(accountid=session['accountid']).first()
        recent_activities=get_recent_activities()
        return render_template (
            "admindashboard.html",
            admin=admin_data,
            total_vehicles=total_vehicles,
            active_rentals=active_rentals,
            upcoming_bookings=upcoming_bookings,
            total_revenue=total_revenue,
            recent_activities=recent_activities)
    else:
        flash('Please log in to view admin dashboard.', 'error')
        return redirect(url_for('login_admin'))
    
@app.route('/adminlogout')
def admin_logout():
    session.pop('admin_logged_in')
    session.pop('accountid')
    flash('You have been logged out.', 'success')
    return redirect(url_for('login_admin'))
    
@app.route('/adminmanage-booking')
def admin_managebooking():
    if 'admin_logged_in' in session:
        admin_data = Admin.query.filter_by(accountid=session['accountid']).first()
        all_bookings = Booking.query.all()
        available_drivers = Driver.query.filter_by(status='Available').all()
        
        return render_template("adminmanage-booking.html",
                               admin=admin_data,
                               all_bookings=all_bookings,
                               available_drivers=available_drivers)
    else:
        flash('Please login as admin to manage bookings', 'error')
        return redirect(url_for('login_admin'))


@app.route('/adminmanage-booking/view-booking/<int:booking_id>')
def adminview_booking(booking_id):
    # 1. Authentication Check: Ensure only an logged-in admin can access this route.
    if 'admin_logged_in' not in session:
        # Return a JSON error with a 401 Unauthorized status code.
        return jsonify(status='error', message='Unauthorized'), 401

    try:
        # 2. Database Query: Retrieve the booking by its ID.
        booking = Booking.query.get(booking_id)

        if booking:
            # 3. Data Retrieval and Formatting: Get all necessary details, including driver name.
            driver_name = "N/A"
            # Only query for a driver if one is required and a driver ID is present.
            if booking.with_driver == 'True' and booking.driver_id:
                driver = Driver.query.get(booking.driver_id)
                if driver:
                    driver_name = driver.name

            # 4. Create a dictionary to hold the booking data.
            # This is essential for converting the data to JSON.
            booking_data = {
                'id': booking.id,
                'fullName': booking.fullName,
                'phoneno': booking.phoneno,
                'vehiclemodel': booking.vehiclemodel,
                'vehicletype': booking.vehicletype,
                'vehiclecategory': booking.vehiclecategory,
                # Format datetime objects to string for JSON serialization.
                'pickupdate': booking.pickupdate.strftime('%Y-%m-%d'),
                'dropoffdate': booking.dropoffdate.strftime('%Y-%m-%d'),
                'pickuptime': booking.pickuptime.strftime('%H:%M') if booking.pickuptime else None,
                'dropofftime': booking.dropofftime.strftime('%H:%M') if booking.dropofftime else None,
                'place': booking.place,
                'driver_name': driver_name,
                'licenseno': booking.licenseno,
                'paymentmethod': booking.paymentmethod,
                'status': booking.status,
                'vehicle_cost': float(booking.vehicle_cost),
                'driver_cost': float(booking.driver_cost),
                'total_cost': float(booking.total_cost),
                'Additionalnotes': booking.Additionalnotes
            }
            # 5. Return the JSON response with a 200 OK status code.
            return jsonify(status='success', booking=booking_data), 200
        else:
            # 6. Handle 'Booking Not Found' error gracefully.
            return jsonify(status='error', message='Booking not found'), 404
    except Exception as e:
        # 7. General Error Handling: Catch any unexpected errors and return a 500 status.
        print(f"Error fetching booking details: {e}")
        return jsonify(status='error', message='An internal error occurred'), 500
    
@app.route('/adminmanage-booking/get-edit-data/<int:booking_id>')
def get_edit_data(booking_id):
    if 'admin_logged_in' not in session:
        return jsonify(status='error', message='Unauthorized'), 401

    try:
        booking = Booking.query.get(booking_id)
        available_drivers=Driver.query.filter_by(status='Available').all()
        
        if booking:
            # Create a dictionary to hold the booking data to be sent as JSON
            booking_data = {
                'id': booking.id,
                'fullName': booking.fullName,
                'phoneno': booking.phoneno,
                'vehiclemodel': booking.vehiclemodel,
                'pickupdate': booking.pickupdate.strftime('%Y-%m-%d'),
                'dropoffdate': booking.dropoffdate.strftime('%Y-%m-%d'),
                'status': booking.status,
                'driver_id': booking.driver_id  # Include driver_id to pre-select it
            }
            return jsonify(status='success', booking=booking_data, available_drivers=[{'id': driver.id, 'name': driver.name} for driver in available_drivers]), 200
        else:
            return jsonify(status='error', message='Booking not found'), 404
    except Exception as e:
        print(f"Error fetching booking data for edit: {e}")
        return jsonify(status='error', message='An internal error occurred'), 500

@app.route('/adminmanage-booking/edit-booking/<int:booking_id>', methods=['POST'])
def adminedit_booking(booking_id):
    if 'admin_logged_in' not in session:
        return jsonify(status='error', message='Unauthorized'), 401
    
    booking = Booking.query.filter_by(id=booking_id).first()

    if not booking:
        return jsonify(status='error', message='Booking not found'), 404

    try:
        new_driver_id_str = request.form.get('assigned_driver')
        old_driver_id = booking.driver_id
        
        # Scenario 1: A new driver is being assigned.
        if new_driver_id_str:
            new_driver_id = int(new_driver_id_str)
            
            # If there was an old driver, check if they have other bookings before freeing them up.
            if old_driver_id and old_driver_id != new_driver_id:
                # Count the number of other uncompleted bookings for the old driver
                other_bookings = Booking.query.filter(
                    Booking.driver_id == old_driver_id,
                    Booking.id != booking_id, # Exclude the current booking
                    Booking.status.in_(['Upcoming', 'Active']) # Check for uncompleted bookings
                ).count()
                
                # If no other uncompleted bookings exist, change the old driver's status to 'Available'.
                if other_bookings == 0:
                    old_driver = Driver.query.get(old_driver_id)
                    if old_driver:
                        old_driver.status = 'Available'
            
            # Assign the new driver and update their status and the booking status
            booking.driver_id = new_driver_id
            booking.status = 'Booked'
            
            new_driver = Driver.query.get(new_driver_id)
            if new_driver:
                new_driver.status = 'Booked'

        # Scenario 2: The driver is being unassigned from this booking.
        elif old_driver_id:
            # Count the number of other uncompleted bookings for the old driver
            other_bookings = Booking.query.filter(
                Booking.driver_id == old_driver_id,
                Booking.id != booking_id, # Exclude the current booking
                Booking.status.in_(['Upcoming', 'Active'])
            ).count()

            # If no other uncompleted bookings exist, change the old driver's status to 'Available'.
            if other_bookings == 0:
                old_driver = Driver.query.get(old_driver_id)
                if old_driver:
                    old_driver.status = 'Available'
            
            booking.driver_id = None
            booking.status = 'Upcoming' # Revert status to 'Upcoming'

        db.session.commit()
        
        return jsonify(status='success', message='Booking and driver status updated successfully!'), 200

    except Exception as e:
        db.session.rollback()
        print(f"Error updating booking: {str(e)}")
        return jsonify(status='error', message=f'An error occurred: {str(e)}'), 500    
    
@app.route('/adminmanage-users')
def admin_manageuser():
    if 'admin_logged_in' in session:
        admin_data= Admin.query.filter_by(accountid=session['accountid']).first()
        all_users = User.query.all()
        all_admins = Admin.query.all()
        active_admin_count= Admin.query.filter_by(status='Active').count()
        return render_template ("adminmanage-user.html",admin=admin_data,users=all_users,admins=all_admins,active_admin_count=active_admin_count)
    else:
        flash('Please login as admin to manage bookings.','error')
        return redirect(url_for('login_admin'))
    
@app.route('/admin-add-admin', methods=['POST'])
def add_admin():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    try:
        fullName = request.form.get('fullName')
        email = request.form.get('email')
        status = request.form.get('status')
        accountid = request.form.get('accountid')
        passcode = request.form.get('passcode')

        new_admin = Admin(
            fullName=fullName,
            email=email,
            status=status,
            accountid=accountid,
            passcode=passcode
        )
        db.session.add(new_admin)
        db.session.commit()
        flash('Admin added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding admin: {str(e)}', 'error')
    
    return redirect(url_for('admin_manageuser'))


@app.route('/admin-reset-password', methods=['POST'])
def admin_reset_password():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    user_id = request.form.get('user_id')
    user_to_update = User.query.get(user_id)
    
    if not user_to_update:
        flash('User not found.', 'error')
        return redirect(url_for('admin_manageuser'))

    try:
        # Generate a new, secure passcode
        new_passcode = str(uuid.uuid4())
        user_to_update.passcode = new_passcode
        db.session.commit()
        
        # In a real app, you would send this passcode to the user's email
        # For this example, we'll just flash it to the screen.
        flash(f'Password for user {user_to_update.email} has been reset. The new passcode is: {new_passcode}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error resetting password: {str(e)}', 'error')
        
    return redirect(url_for('admin_manageuser'))

@app.route('/admin-block-user', methods=['POST'])
def admin_block_user():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    user_id = request.form.get('user_id')
    user_to_update = User.query.get(user_id)
    
    if not user_to_update:
        flash('User not found.', 'error')
        return redirect(url_for('admin_manageuser'))

    try:
        # Change the user's status to 'Blocked'
        user_to_update.status = 'Blocked'
        db.session.commit()
        
        flash(f'User {user_to_update.email} has been successfully blocked.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error blocking user: {str(e)}', 'error')
        
    return redirect(url_for('admin_manageuser'))

@app.route('/admin-unblock-user', methods=['POST'])
def admin_unblock_user():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    user_id = request.form.get('user_id')
    user_to_update = User.query.get(user_id)
    
    if not user_to_update:
        flash('User not found.', 'error')
        return redirect(url_for('admin_manageuser'))

    try:
        # Change the user's status to 'Active'
        user_to_update.status = 'Active'
        db.session.commit()
        
        flash(f'User {user_to_update.email} has been successfully unblocked.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error unblocking user: {str(e)}', 'error')
        
    return redirect(url_for('admin_manageuser'))

@app.route('/admin-change-status', methods=['POST'])
def admin_change_status():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    admin_count = Admin.query.count()
    if admin_count <= 1:
        flash('Cannot change user status: only one admin account exists. Multiple admins are required for this action.', 'error')
        return redirect(url_for('admin_manageuser'))
    
    admin_id = request.form.get('admin_id')
    new_status = request.form.get('new_status')
    
    admin_to_update = Admin.query.get(admin_id)
    
    if not admin_to_update:
        flash('Admin not found.', 'error')
        return redirect(url_for('admin_manageuser'))

    try:
        admin_to_update.status = new_status
        db.session.commit()
        flash(f'Admin status for {admin_to_update.email} successfully changed to {new_status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error changing admin status: {str(e)}', 'error')
        
    return redirect(url_for('admin_manageuser'))


@app.route('/admin-reset-passcode', methods=['POST'])
def admin_reset_passcode():
    if 'admin_logged_in' not in session:
        flash('Permission denied.', 'error')
        return redirect(url_for('login_admin'))
    
    admin_id = request.form.get('admin_id')
    admin_to_update = Admin.query.get(admin_id)
    
    if not admin_to_update:
        flash('Admin not found.', 'error')
        return redirect(url_for('admin_manageuser'))

    try:
        new_passcode = str(uuid.uuid4())
        admin_to_update.passcode = new_passcode
        db.session.commit()
        
        # In a real app, you would securely send this passcode via email.
        # For this example, we'll flash it.
        flash(f'Passcode for admin {admin_to_update.email} has been reset. The new passcode is: {new_passcode}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error resetting admin passcode: {str(e)}', 'error')
        
    return redirect(url_for('admin_manageuser'))

@app.route('/adminmanage-vehicles')
def admin_managevehicles():
    if 'admin_logged_in' in session:
        admin_data = Admin.query.filter_by(accountid=session['accountid']).first()
        
        # Query all vehicles from the single, unified Vehicle table
        all_vehicles = Vehicle.query.all()
        
        return render_template("adminmanage-vehicles.html", admin=admin_data, vehicles=all_vehicles)
    else:
        flash('Please login as admin to manage vehicles.', 'error')
        return redirect(url_for('login_admin'))


@app.route('/admin-vehicle-actions', methods=['POST'])
def admin_vehicle_actions():
    if 'admin_logged_in' not in session:
        flash('Please login as admin.', 'error')
        return redirect(url_for('login_admin'))

    action = request.form.get('action')
    vehicle_id = request.form.get('vehicleId')
    vehicle_type_from_form = request.form.get('vehicleType')

    # Determine the actual vehicle type, handling the 'other' option
    if vehicle_type_from_form == 'other':
        vehicle_type = request.form.get('otherVehicleType')
        if not vehicle_type:
            flash('Custom vehicle type is required.', 'error')
            return redirect(url_for('admin_managevehicles'))
    else:
        vehicle_type = vehicle_type_from_form

    if action == 'add':
        # Safely retrieve all form data to avoid KeyErrors
        form_data = {
            'model': request.form.get('vehicleModel'),
            'priceperday': request.form.get('pricePerDay'),
            'status': request.form.get('vehicleStatus', 'Available'),
            'licenseplate': request.form.get('licensePlate'),
            'color': request.form.get('vehicleColor'),
            'year': request.form.get('vehicleYear'),
            'type': vehicle_type,
            'features': request.form.get('features', 'N/A'),
            'fueltype': request.form.get('fuelType'),
            'seats': request.form.get('seats'),
            'vehicle_category': request.form.get('category', 'N/A'),
        }

        # Handle required fields first
        if not form_data['model'] or not form_data['priceperday'] or not form_data['licenseplate']:
            flash('Model, Price, and License Plate are required fields.', 'error')
            return redirect(url_for('admin_managevehicles'))
        
        # New validation for color and fuel type
        if not form_data['color'] or not form_data['fueltype']:
            flash('Color and Fuel Type are required fields.', 'error')
            return redirect(url_for('admin_managevehicles'))

        try:
            last_vehicle = Vehicle.query.order_by(Vehicle.id.desc()).first()
            if last_vehicle:
                # If a last vehicle exists, set the new ID to be one greater
                new_id = last_vehicle.id + 1
            else:
                # If the table is empty, start the ID at 1
                new_id = 1
            # Convert numeric fields to the correct type, handling potential errors
            price_per_day = float(form_data['priceperday'])
            year = int(form_data['year']) if form_data['year'] else None
            seats = int(form_data['seats']) if form_data['seats'] else None

            new_vehicle = Vehicle(
                id=new_id,
                model=form_data['model'],
                priceperday=price_per_day,
                status=form_data['status'],
                licenseplate=form_data['licenseplate'],
                color=form_data['color'],
                year=year,
                type=form_data['type'],
                features=form_data['features'],
                fueltype=form_data['fueltype'],
                seats=seats,
                vehicle_category=form_data['vehicle_category']
            )

            db.session.add(new_vehicle)
            db.session.commit()
            flash(f'Successfully added new {vehicle_type}.', 'success')

        except (ValueError, TypeError):
            db.session.rollback()
            flash('Invalid data for one or more fields. Please ensure numerical values are entered correctly.', 'error')
        except IntegrityError:
            db.session.rollback()
            flash('A vehicle with that license plate might already exist.', 'error')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding vehicle: {str(e)}', 'error')

    elif action == 'edit':
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle:
            flash('Vehicle not found.', 'error')
            return redirect(url_for('admin_managevehicles'))

        try:
            # Safely retrieve data for updating and prevent empty strings
            model = request.form.get('vehicleModel')
            if model:
                vehicle.model = model

            price_per_day = request.form.get('pricePerDay')
            if price_per_day:
                vehicle.priceperday = float(price_per_day)

            status = request.form.get('vehicleStatus')
            if status:
                vehicle.status = status

            license_plate = request.form.get('licensePlate')
            if license_plate:
                vehicle.licenseplate = license_plate

            color = request.form.get('vehicleColor')
            if color:
                vehicle.color = color
            else:
                flash('Color cannot be empty.', 'error')
                return redirect(url_for('admin_managevehicles'))

            year = request.form.get('vehicleYear')
            if year:
                vehicle.year = int(year)
            else:
                vehicle.year = None

            vehicle.type = vehicle_type

            features = request.form.get('features')
            if features:
                vehicle.features = features
            else:
                vehicle.features = 'N/A'
            
            fuel_type = request.form.get('fuelType')
            if fuel_type:
                vehicle.fueltype = fuel_type
            else:
                flash('Fuel Type cannot be empty.', 'error')
                return redirect(url_for('admin_managevehicles'))

            seats = request.form.get('seats')
            if seats:
                vehicle.seats = int(seats)
            else:
                vehicle.seats = None

            category = request.form.get('category')
            if category:
                vehicle.vehicle_category = category
            else:
                vehicle.vehicle_category = 'N/A'

            db.session.commit()
            flash('Vehicle updated successfully.', 'success')

        except (ValueError, TypeError):
            db.session.rollback()
            flash('Invalid data for one or more fields. Please ensure numerical values are entered correctly.', 'error')
        except IntegrityError:
            db.session.rollback()
            flash('A vehicle with that license plate might already exist.', 'error')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating vehicle: {str(e)}', 'error')
    
    elif action == 'delete':
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle:
            flash('Vehicle not found.', 'error')
        else:
            try:
                db.session.delete(vehicle)
                db.session.commit()
                flash('Vehicle deleted successfully.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error deleting vehicle: {str(e)}', 'error')

    return redirect(url_for('admin_managevehicles'))

@app.route('/adminreports&analytics')
def admin_reportsanalytics():
    if 'admin_logged_in' in session:
        admin_data = Admin.query.filter_by(accountid=session['accountid']).first()
        bookings = Booking.query.all()
        bookings_rental_days = []
        for booking in bookings:
            pickupdate_str = booking.pickupdate.strftime('%Y-%m-%d')
            dropoffdate_str = booking.dropoffdate.strftime('%Y-%m-%d')
            pickupdate = date.fromisoformat(pickupdate_str)
            dropoffdate = date.fromisoformat(dropoffdate_str)
            rental_days = (dropoffdate - pickupdate).days + 1
            
            userid = booking.user_id
            users = User.query.all()
            user = None
            for u in users:
                if u.id == userid:
                    user = u.fullName
                    break
            
            # Fetch the payment status for the current booking
            payment_record = Payments.query.filter_by(booking_id=booking.id).first()
            payment_status = payment_record.status if payment_record else 'N/A' # Set status to 'N/A' if no payment record exists
            
            # Append a dictionary with the booking object, rental_days, and payment status
            bookings_rental_days.append({
                'id': booking.id,
                'user': user,
                'vehiclemodel': booking.vehiclemodel,
                'vehicletype': booking.vehicletype,
                'rental_days': rental_days,
                'total_cost': booking.total_cost,
                'status': booking.status,
                'payment_status': payment_status # Add the payment status here
            })
            
        total_bookings = Booking.query.count()
        total_revenue = get_total_revenue()
        active_users = User.query.filter_by(status='Active').count()
        active_bookings = Booking.query.filter_by(status='Active').count()
        total_vehicles = get_total_vehicles()
        utilization_rate = (active_bookings / total_vehicles * 100) if total_vehicles > 0 else 0

        booking_status_counts = db.session.query(Booking.status, func.count()).group_by(Booking.status).all()
        booking_status_data = {status: count for status, count in booking_status_counts}

        today = datetime.now()
        start_date = today - timedelta(days=180)

        monthly_revenue_raw = db.session.query(
            func.date_format(Booking.timestamp, '%Y-%m'),
            func.sum(Booking.total_cost)
        ).filter(
            Booking.timestamp >= start_date,
            Booking.status.in_(['Completed', 'Active'])
        ).group_by(
            func.date_format(Booking.timestamp, '%Y-%m')
        ).order_by(
            func.date_format(Booking.timestamp, '%Y-%m')
        ).all()

        monthly_revenue_labels = [datetime.strptime(row[0], '%Y-%m').strftime('%b %Y') for row in monthly_revenue_raw]
        monthly_revenue_values = [row[1] if row[1] is not None else 0.0 for row in monthly_revenue_raw]

        return render_template(
            "adminreports&analytics.html",
            admin=admin_data,
            bookings_rental_days=bookings_rental_days,
            total_bookings=total_bookings,
            active_users=active_users,
            total_revenue=total_revenue,
            utilization_rate=utilization_rate,
            booking_status_data=booking_status_data,
            monthly_revenue_labels=monthly_revenue_labels,
            monthly_revenue_values=monthly_revenue_values
        )
    else:
        flash('Please login as admin for report and analytics.', 'error')
        return redirect(url_for('login_admin'))


    

# In your Flask app, adjust the admin_systemsetting route:
@app.route('/admin/system-setting', methods=['GET', 'POST'])
def admin_systemsetting():
    if 'admin_logged_in' in session:
        admin= Admin.query.filter_by(accountid=session['accountid']).first()
    else:
        flash('Please login as admin for system setting.','error')
        return redirect(url_for('login_admin'))
    if request.method == 'POST':
        try:
            # Create a dictionary from the form data
            form_data = request.form.to_dict()
            
            # Handle checkboxes specifically (checked = 'on' or undefined)
            form_data['sendBookingConfirmations'] = 'sendBookingConfirmations' in request.form
            form_data['sendReminderEmails'] = 'sendReminderEmails' in request.form
            form_data['requireStrongPasswords'] = 'requireStrongPasswords' in request.form

            # Iterate over the form data and save/update settings
            for key, value in form_data.items():
                setting = Setting.query.filter_by(key=key).first()
                if setting:
                    # Update existing setting
                    setting.value = str(value)
                else:
                    # Create a new setting if it doesn't exist
                    new_setting = Setting(key=key, value=str(value), description=key)
                    db.session.add(new_setting)
            
            db.session.commit()
            flash('Settings updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {e}', 'error')
        
        return redirect(url_for('admin_systemsetting'))
    
    # GET request: fetch all settings from the database
    settings = {s.key: s.value for s in Setting.query.all()}
    
    # Convert string boolean values back to actual booleans for Jinja2
    for key in ['sendBookingConfirmations', 'sendReminderEmails', 'requireStrongPasswords', 'enableTwoFactorAuth', 'enableOnlinePayment']:
        settings[key] = settings.get(key) == 'True'

    return render_template("adminsystem-setting.html", settings=settings,admin=admin)


def manage_driver_statuses():
    # Find all bookings that are either 'Completed' or 'Canceled'
    finished_bookings = Booking.query.filter(
        Booking.status.in_(['Completed', 'Canceled'])
    ).all()
    
    # Create a set of unique driver IDs from these bookings to avoid redundant checks
    driver_ids_to_check = {booking.driver_id for booking in finished_bookings if booking.driver_id}

    for driver_id in driver_ids_to_check:
        driver = Driver.query.get(driver_id)
        if driver:
            # Check if this driver has any other active or upcoming bookings
            is_busy = Booking.query.filter(
                (Booking.driver_id == driver_id) &
                (Booking.status.in_(['Upcoming', 'Active']))
            ).first()

            # If the driver has no other active or upcoming bookings, set them to 'Available'
            if not is_busy and driver.status != 'Available':
                driver.status = 'Available'
                db.session.add(driver)
                print(f"Driver ID {driver_id} status updated to 'Available'.")
    
    db.session.commit()


@app.route('/adminmanagedrivers')
def admin_managedrivers():
    if 'admin_logged_in' in session:
        manage_driver_statuses()
        drivers = Driver.query.all()
        admin =  Admin.query.filter_by(accountid=session['accountid']).first()
        return render_template('adminmanage-drivers.html', drivers=drivers, admin=admin)
    flash('Please login as admin for manage drivers functionality!','error')
    return redirect(url_for('admin_login'))

# New route to handle adding a new driver
@app.route('/adminmanagedrivers/add', methods=['POST'])
def add_new_driver():
    try:
        # Get data from the form
        name = request.form['name']
        address = request.form['address']
        licenseno = request.form['licenseno']
        phoneno = request.form['phoneno']
        
        # Check for unique constraints before adding
        existing_driver = Driver.query.filter(
            (Driver.licenseno == licenseno) | 
            (Driver.phoneno == phoneno)
        ).first()

        if existing_driver:
            flash('A driver with this license number or phone number already exists.', 'error')
            return redirect(url_for('admin_managedrivers'))

        # Create a new Driver object with default status 'Available'
        new_driver = Driver(
            name=name,
            address=address,
            licenseno=licenseno,
            phoneno=phoneno,
            status='Available'
        )
        
        # Add to the database and commit
        db.session.add(new_driver)
        db.session.commit()
        
        flash('New driver added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {str(e)}', 'error')
    
    return redirect(url_for('admin_managedrivers'))

@app.route('/adminmanagedrivers/<int:driver_id>/update-status', methods=['POST'])
def update_driver_status(driver_id):
    new_status = request.form.get('new_status')
    driver = Driver.query.get_or_404(driver_id)

    has_active_booking = Booking.query.filter(
        Booking.driver_id == driver.id,
        Booking.status.in_(['Active', 'Upcoming']) 
    ).first()

    if has_active_booking:
        flash("Error: Cannot change driver status. Driver is assigned to an active or upcoming booking.", 'error')
        return redirect(url_for('admin_managedrivers'))


    if new_status and new_status in ['Available', 'On Leave', 'Inactive']:
        driver.status = new_status
        db.session.commit()
        flash(f"Driver status for {driver.name} has been updated to {new_status}.", 'success')
    else:
        flash("Invalid status selected. The status was not changed.", 'error')
    
    return redirect(url_for('admin_managedrivers'))

@app.route('/adminmanagedrivers/<string:driver_id>/delete', methods=['POST'])
def delete_driver(driver_id):
    # Find the driver by their ID.
    driver = Driver.query.get(driver_id)

    # Check if the driver exists.
    if not driver:
        flash('Driver not found.', 'error')
        return redirect(url_for('admin_managedrivers'))

    # Prevent deletion if the driver is currently booked.
    if driver.status == 'Booked':
        flash('Cannot delete a driver who is currently booked.', 'error')
        return redirect(url_for('admin_managedrivers'))

    try:
        # Delete the driver from the database session.
        db.session.delete(driver)
        # Commit the changes to the database.
        db.session.commit()
        flash(f'Driver "{driver.name}" has been successfully deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while deleting the driver: {e}', 'error')

    return redirect(url_for('admin_managedrivers'))


if __name__ == '__main__':
    app.run(debug=True)


