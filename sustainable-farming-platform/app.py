# app.py
# ============================================================
# ENTRY POINT of the Sustainable Farming Gamification Platform.
# Run this file with: python app.py
#
# This file's ONLY job is to build and launch the Flask app.
# It does NOT contain business logic - that lives in services/,
# and it does NOT define routes directly - those live in routes/.
# This separation is what makes the project "modular."
# ============================================================

from flask import Flask, render_template
from config import Config
from models import db


def create_app():
    """
    Application Factory Pattern.

    Instead of creating the Flask app as a global variable at the top of
    the file, we build it inside a function. This:
      1. Makes automated testing easier (call create_app() fresh each time)
      2. Avoids circular imports between models/routes and the app itself
      3. Lets us create multiple configured app instances later if needed
    """

    app = Flask(__name__)
    app.config.from_object(Config)

    # Connect our shared SQLAlchemy `db` object to this Flask app instance.
    db.init_app(app)

    # --- Register Blueprints ---
    # Each blueprint groups related routes (login/register, dashboard,
    # tasks, leaderboard, rewards, admin) into its own file under routes/.
    # Imports happen inside this function to avoid circular-import issues.
    from routes.auth_routes import auth_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.task_routes import task_bp
    from routes.leaderboard_routes import leaderboard_bp
    from routes.reward_routes import reward_bp
    from routes.admin_routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(leaderboard_bp)
    app.register_blueprint(reward_bp)
    app.register_blueprint(admin_bp)

    # Root landing page (public, no login required).
    @app.route('/')
    def home():
        return render_template('index.html')

    # Creates all database tables (from every model file) if they don't
    # already exist. Safe to run every startup - it won't wipe existing data.
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    # debug=True gives detailed error pages + auto-reload while developing.
    # Turn this OFF (debug=False) before any real deployment.
    app.run(debug=True)
