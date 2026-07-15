# models/badge.py
# ============================================================
# Defines Badge (the catalog of achievements) and UserBadge (which
# badges a specific user has actually earned - a many-to-many link).
# ============================================================

from models import db


class Badge(db.Model):
    """One achievement definition, e.g. 'Tree Planter', 'Water Saver'."""
    __tablename__ = 'badges'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    icon = db.Column(db.String(10), nullable=False, default='🏅')

    # Machine-readable rule the gamification engine checks against, e.g.
    # 'category_count:Planting:5' means "complete 5 tasks in the Planting
    # category". Keeping this as a simple parseable string means new
    # badges can be added by an admin later without new code.
    criteria = db.Column(db.String(120), nullable=False)

    user_badges = db.relationship('UserBadge', backref='badge', lazy=True)

    def __repr__(self):
        return f'<Badge {self.name}>'


class UserBadge(db.Model):
    """Records that a specific user has earned a specific badge."""
    __tablename__ = 'user_badges'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    earned_date = db.Column(db.DateTime, server_default=db.func.now())

    # Prevents the same badge being awarded twice to the same user.
    __table_args__ = (db.UniqueConstraint('user_id', 'badge_id', name='unique_user_badge'),)
