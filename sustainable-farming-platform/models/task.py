# models/task.py
# ============================================================
# Defines the Task table - the catalog of sustainable farming
# activities users can complete (tree plantation, crop rotation, etc.).
# Admins manage this list; farmers submit against it.
# ============================================================

from models import db


class Task(db.Model):
    """One sustainable farming activity that earns points when completed."""
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)

    # Grouping used for filtering/display, e.g. 'Water Management',
    # 'Soil Health', 'Waste Management', 'Planting'.
    category = db.Column(db.String(60), nullable=False)

    # How many points completing this task awards.
    points_value = db.Column(db.Integer, nullable=False, default=10)

    # Emoji or short icon code shown in the UI (keeps things simple -
    # no image upload pipeline needed for icons).
    icon = db.Column(db.String(10), nullable=False, default='🌱')

    # Lets admins retire a task without deleting historical submissions
    # that reference it (deleting would break foreign key history).
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    submissions = db.relationship('Submission', backref='task', lazy=True)

    def __repr__(self):
        return f'<Task {self.title}>'
