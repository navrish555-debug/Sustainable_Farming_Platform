# routes/leaderboard_routes.py
# ============================================================
# Ranks all farmers by points, highest first. Simple all-time
# leaderboard - a great place to extend later with weekly/monthly
# filters (mentioned in the "future enhancements" section of the README).
# ============================================================

from flask import Blueprint, render_template, session
from models import User
from routes.decorators import login_required

leaderboard_bp = Blueprint('leaderboard', __name__, url_prefix='/leaderboard')


@leaderboard_bp.route('/')
@login_required
def leaderboard_home():
    # Only rank farmers, not admin accounts - admins aren't competing.
    top_users = (
        User.query
        .filter_by(role='farmer')
        .order_by(User.points.desc())
        .limit(50)
        .all()
    )

    current_user_id = session['user_id']

    return render_template(
        'dashboard/leaderboard.html',
        top_users=top_users,
        current_user_id=current_user_id,
    )
