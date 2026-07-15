# models/__init__.py
# ============================================================
# This file creates the single shared SQLAlchemy database object (`db`)
# that every model file imports and attaches its tables to, and that
# app.py connects to the actual Flask app via db.init_app(app).
#
# Having ONE shared `db` object (instead of each model creating its own)
# is essential - it's how SQLAlchemy knows all these tables belong to
# the same database.
# ============================================================

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Importing the model classes here means "from models import db, User, Task"
# etc. works from anywhere in the app, and means db.create_all() in app.py
# can see every table definition.
from models.user import User
from models.task import Task
from models.submission import Submission
from models.badge import Badge, UserBadge
from models.reward import Reward, RewardRedemption
from models.notification import Notification
