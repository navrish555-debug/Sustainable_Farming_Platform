# routes/decorators.py
# ============================================================
# Shared route "guards" - small wrapper functions that protect
# routes from being accessed by the wrong kind of visitor
# (e.g. blocking /dashboard for logged-out visitors, or blocking
# /admin for regular farmers). Defining these once here means
# every route file can reuse them with a simple @decorator line.
# ============================================================

from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(view_func):
    """Redirects to the login page if no user is logged in."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'error')
            return redirect(url_for('auth.login'))
        return view_func(*args, **kwargs)
    return wrapped


def admin_required(view_func):
    """Redirects non-admins away from admin-only pages."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'error')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'admin':
            flash('You do not have permission to view that page.', 'error')
            return redirect(url_for('dashboard.dashboard_home'))
        return view_func(*args, **kwargs)
    return wrapped
