# models/user.py
# ============================================================
# Defines the User table - every farmer/admin account on the platform.
# ============================================================

from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash
from models import db


class User(db.Model):
    """
    Represents one registered user (farmer or admin).

    Gamification fields live directly on the user row (points, level,
    streak) rather than being recalculated from scratch every page load -
    this keeps dashboard/leaderboard queries fast, since we just read a
    number instead of summing every submission every time.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)

    # We NEVER store the plain-text password. Only the hashed version.
    password_hash = db.Column(db.String(255), nullable=False)

    # 'farmer' (regular user) or 'admin' (manages the platform).
    role = db.Column(db.String(20), nullable=False, default='farmer')

    # --- Gamification state ---
    points = db.Column(db.Integer, nullable=False, default=0)
    level = db.Column(db.Integer, nullable=False, default=1)
    streak_count = db.Column(db.Integer, nullable=False, default=0)
    last_activity_date = db.Column(db.Date, nullable=True)

    joined_date = db.Column(db.DateTime, server_default=db.func.now())

    # --- Relationships ---
    # These let us write "user.submissions" in Python and SQLAlchemy
    # automatically fetches the related rows via a JOIN behind the scenes.
    submissions = db.relationship('Submission', backref='user', lazy=True)
    badges = db.relationship('UserBadge', backref='user', lazy=True)
    redemptions = db.relationship('RewardRedemption', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)

    def set_password(self, plain_password):
        """Hashes and stores a password. Called during registration."""
        self.password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password):
        """Compares a login attempt's password against the stored hash."""
        return check_password_hash(self.password_hash, plain_password)

    def points_to_next_level(self, points_per_level):
        """How many points are needed to reach the next level."""
        current_level_floor = (self.level - 1) * points_per_level
        return (current_level_floor + points_per_level) - self.points

    def level_progress_percent(self, points_per_level):
        """Percentage progress (0-100) through the current level."""
        current_level_floor = (self.level - 1) * points_per_level
        earned_this_level = self.points - current_level_floor
        return max(0, min(100, int((earned_this_level / points_per_level) * 100)))

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.email}>'
