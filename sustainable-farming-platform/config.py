# config.py
# ============================================================
# Central configuration file. Keeping settings here (instead of
# scattered across the app) means we can change behavior without
# touching business logic.
# ============================================================

import os

# Absolute path to this project's root folder. Building paths this way
# means the app works correctly no matter which folder you run it from.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuration values loaded into the Flask app at startup."""

    # Used by Flask to cryptographically sign session cookies (keeps
    # login sessions secure/tamper-proof). In real production this should
    # come from an environment variable, not be hardcoded in source code.
    SECRET_KEY = 'dev-secret-key-change-this-before-real-deployment'

    # Where our SQLite database file lives on disk.
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'database', 'farming_platform.db')

    # Disables an SQLAlchemy feature we don't use; avoids a startup warning
    # and a small amount of unnecessary memory overhead.
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Points required to advance one level. Centralizing this "game rule"
    # here means the whole gamification engine can reference one source
    # of truth instead of a magic number buried in code.
    POINTS_PER_LEVEL = 500
