from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from backend.models.db_schema import db, User

auth_bp = Blueprint('auth', __name__)

# -------------------------
# Landing Page
# -------------------------
@auth_bp.route('/')
def index():
    return render_template('index.html')

# -------------------------
# Tourist Login Page (GET)
# -------------------------
@auth_bp.route('/tourist/login')
def tourist_login_page():
    return render_template('tourist/login.html')

# -------------------------
# Tourist Signup Page (GET)
# -------------------------
@auth_bp.route('/tourist/signup')
def tourist_signup_page():
    return render_template('tourist/signup.html')

# -------------------------
# Login (POST)
# -------------------------
from flask import jsonify

from flask import jsonify

@auth_bp.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password, password):
        return jsonify({
            "status": "error",
            "message": "Invalid email or password"
        }), 401

    login_user(user)

    return jsonify({
        "status": "success",
        "redirect": url_for('monitoring.dashboard')
    })


# -------------------------
# Signup (POST)
# -------------------------
@auth_bp.route('/signup', methods=['POST'])
def signup():
    print("FORM DATA:", dict(request.form))
    name = request.form.get('name')
    email = request.form.get('email')
    age = request.form.get('age')
    gender = request.form.get('gender')
    mobile = request.form.get('mobile')
    password = request.form.get('password')

    # 🔒 Safety check
    if not name or not email or not age or not gender or not mobile or not password:
        flash('All fields are required', 'warning')
        return redirect(url_for('auth.tourist_signup_page'))

    if User.query.filter_by(email=email).first():
        flash('Email already registered', 'warning')
        return redirect(url_for('auth.tourist_signup_page'))

    hashed_password = generate_password_hash(password)

    new_user = User(
        name=name,
        email=email,
        age=age,
        gender=gender,
        mobile=mobile,
        password=hashed_password
    )


    db.session.add(new_user)
    db.session.commit()

    # ✅ NO AUTO-LOGIN (IMPORTANT CHANGE)
    flash('Signup successful! Please log in.', 'success')
    return redirect(url_for('auth.tourist_login_page'))

# -------------------------
# Logout
# -------------------------
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.index'))

# -------------------------
# Profile
# -------------------------
@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.blood_type = request.form.get('blood_type')
        current_user.allergies = request.form.get('allergies')
        current_user.emergency_contact = request.form.get('emergency_contact')
        current_user.medical_conditions = request.form.get('conditions')

        # 🔐 Blockchain hash stub (future)
        # current_user.medical_data_hash = blockchain_service.store_data(...)

        db.session.commit()
        flash('Profile updated & secured!', 'success')
        return redirect(url_for('monitoring.dashboard'))

    return render_template('tourist/profile.html')
