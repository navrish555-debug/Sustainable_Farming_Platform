# routes/auth_routes.py
# ============================================================
# Handles account creation, login, and logout.
#
# We use Flask's built-in `session` (a secure, signed cookie) to
# remember who's logged in between page requests - it stores just
# the user's id and role, never their password.
# ============================================================

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User

# Blueprint groups all these routes under the name 'auth' and lets
# app.py register them with one line: app.register_blueprint(auth_bp)
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Shows the registration form (GET) and creates the account (POST)."""

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # --- Basic server-side validation ---
        # We never trust the browser alone - a user could bypass the
        # HTML form entirely and send bad data directly.
        if not name or not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('auth/register.html')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with that email already exists.', 'error')
            return render_template('auth/register.html')

        # --- Create the account ---
        new_user = User(name=name, email=email, role='farmer')
        new_user.set_password(password)  # hashes it - see models/user.py
        db.session.add(new_user)
        db.session.commit()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    # GET request -> just show the empty form
    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Shows the login form (GET) and authenticates the user (POST)."""

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        # check_password() compares against the stored HASH, never the
        # plain password - see models/user.py for how hashing works.
        if user is None or not user.check_password(password):
            flash('Incorrect email or password.', 'error')
            return render_template('auth/login.html')

        # Store just enough info in the session to identify this user
        # on future requests. This is what "being logged in" means.
        session['user_id'] = user.id
        session['user_name'] = user.name
        session['role'] = user.role

        flash(f'Welcome back, {user.name}!', 'success')

        if user.role == 'admin':
            return redirect(url_for('admin.admin_dashboard'))
        return redirect(url_for('dashboard.dashboard_home'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    """Clears the session, effectively logging the user out."""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
