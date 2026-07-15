# routes/dashboard_routes.py
# ============================================================
# The main personalized dashboard a farmer sees after logging in:
# their points, level, streak, recent activity, and notifications.
# ============================================================

from flask import Blueprint, render_template, session
from config import Config
from models import User, Submission, Notification
from routes.decorators import login_required

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def dashboard_home():
    user = User.query.get(session['user_id'])

    # Most recent 5 completed tasks, newest first - gives the user a
    # quick "what have I done lately" view.
    recent_submissions = (
        Submission.query
        .filter_by(user_id=user.id)
        .order_by(Submission.submitted_date.desc())
        .limit(5)
        .all()
    )

    # Most recent 5 notifications.
    recent_notifications = (
        Notification.query
        .filter_by(user_id=user.id)
        .order_by(Notification.created_date.desc())
        .limit(5)
        .all()
    )

    total_tasks_done = Submission.query.filter_by(user_id=user.id).count()

    return render_template(
        'dashboard/dashboard.html',
        user=user,
        recent_submissions=recent_submissions,
        recent_notifications=recent_notifications,
        total_tasks_done=total_tasks_done,
        points_per_level=Config.POINTS_PER_LEVEL,
    )
