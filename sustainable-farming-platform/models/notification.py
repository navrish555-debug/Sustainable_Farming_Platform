# models/notification.py
# ============================================================
# Defines the Notification table - short messages shown to a user
# (e.g. "You earned the Tree Planter badge!").
# ============================================================

from models import db


class Notification(db.Model):
    """One notification message belonging to a specific user."""
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    icon = db.Column(db.String(10), nullable=False, default='🔔')
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_date = db.Column(db.DateTime, server_default=db.func.now())

    def __repr__(self):
        return f'<Notification user={self.user_id}>'
