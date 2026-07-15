# models/submission.py
# ============================================================
# Defines the Submission table - a record of a user marking a
# task as done. This is the event that triggers the gamification
# engine (points, streaks, badges).
# ============================================================

from models import db


class Submission(db.Model):
    """One instance of a user completing (checking off) a task."""
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)

    # 'approved' by default since we use a simple self-reported checkbox
    # (no photo review workflow) - kept as a status field anyway so the
    # admin panel or a future photo-proof feature can extend this later
    # without changing the schema.
    status = db.Column(db.String(20), nullable=False, default='approved')

    points_awarded = db.Column(db.Integer, nullable=False, default=0)
    submitted_date = db.Column(db.DateTime, server_default=db.func.now())

    def __repr__(self):
        return f'<Submission user={self.user_id} task={self.task_id}>'
