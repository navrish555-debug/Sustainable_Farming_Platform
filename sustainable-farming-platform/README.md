# GrowField — Gamified Platform to Promote Sustainable Farming Practices

A full-stack web application that motivates farmers to adopt sustainable practices
(tree planting, crop rotation, composting, drip irrigation, rainwater harvesting,
organic farming, waste management) through points, levels, streaks, badges, and
redeemable rewards.

**Stack:** Python Flask, SQLite (via Flask-SQLAlchemy), HTML/CSS/JavaScript (server-rendered with Jinja2).

---

## 1. Setup Instructions (Windows / VS Code)

1. **Extract the zip** and open the folder in VS Code.

2. **Create a virtual environment** (open a PowerShell terminal in VS Code: `` Ctrl+` ``):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   You should see `(venv)` appear at the start of the terminal line.

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the app** (this also auto-creates the SQLite database and all tables):
   ```powershell
   python app.py
   ```

5. **Load sample data** (in a *second* terminal, with the venv activated, while `app.py` is still running or after stopping it):
   ```powershell
   python seed_data.py
   ```
   This creates:
   - Admin login: `admin@farmplatform.com` / `admin123`
   - Demo farmer login: `farmer@example.com` / `farmer123`
   - 10 sample sustainable farming tasks
   - 6 sample badges
   - 4 sample rewards

6. Open your browser to **http://127.0.0.1:5000**

---

## 2. Project Structure

```
sustainable-farming-platform/
├── app.py                  # Entry point (app factory, run this file)
├── config.py                # App configuration
├── seed_data.py              # Populates sample data
├── requirements.txt
├── models/                   # Database tables (SQLAlchemy ORM)
├── routes/                   # Flask blueprints (URL handlers, grouped by feature)
├── services/                 # Business logic: gamification engine, notifications
├── templates/                 # Jinja2 HTML templates
├── static/css, static/js     # Styling and small client-side scripts
└── database/                 # SQLite .db file lives here (auto-created)
```

---

## 3. Feature Walkthrough

| Feature | Where it lives |
|---|---|
| Registration / Login (hashed passwords, sessions) | `routes/auth_routes.py` |
| Personalized dashboard (points, level, streak, tree-ring visual) | `routes/dashboard_routes.py` |
| Task catalog + "mark as done" | `routes/task_routes.py` |
| Points / levels / streaks / badge engine | `services/gamification_engine.py` |
| Leaderboard | `routes/leaderboard_routes.py` |
| Rewards + redemption | `routes/reward_routes.py` |
| User profile (badges, redemption history) | `routes/reward_routes.py` (`/rewards/profile`) |
| Notifications | `models/notification.py`, `services/notification_service.py` |
| Admin panel (manage users/tasks/rewards, stats) | `routes/admin_routes.py` |

---

## 4. Gamification Rules

- **Points:** each task has a fixed point value, awarded on completion.
- **Levels:** `level = (total_points // 500) + 1` (500 points/level, configurable in `config.py`).
- **Streaks:** completing at least one task on consecutive calendar days increases the streak by 1; missing a day resets it to 1.
- **Badges:** rule-based, checked after every task completion (see `services/gamification_engine.py`). Supported rule types: total tasks completed, tasks completed in a specific category, streak length, total points.
- **Rewards:** redeemable once a user has enough points; stock is optional (admin can set unlimited).

---

## 5. Testing Instructions

Manual test checklist:
1. Register a new account → should redirect to login with a success message.
2. Log in with wrong password → should show an error, not log you in.
3. Log in with the demo farmer → dashboard should show 0 points/Level 1 initially.
4. Go to Tasks → mark one task done → points should increase, a flash message confirms it, and a notification appears on the dashboard.
5. Complete enough tasks to cross 500 points → confirm "Level up" message and level increases.
6. Complete tasks on two different days → confirm streak increases (you can test by editing `last_activity_date` directly in the DB with a SQLite browser, or just trust the logic — see the docstring in `_update_streak`).
7. Redeem a reward you can't afford → should show an error and not deduct points.
8. Redeem an affordable reward → points deducted, appears in profile's redemption history.
9. Log in as admin → try adding a task/reward → confirm it appears immediately in the farmer's task/reward list.
10. Try visiting `/admin` while logged in as a farmer → should be redirected away.

---

## 6. Deployment Guidance

This project runs locally by design for a demo/viva. To deploy for real:
1. Set `debug=False` in `app.py`.
2. Move `SECRET_KEY` out of `config.py` into an environment variable.
3. Replace SQLite with PostgreSQL for multi-user production traffic (Flask-SQLAlchemy makes this a one-line `SQLALCHEMY_DATABASE_URI` change).
4. Host on a platform like Render, Railway, or PythonAnywhere (all have free tiers suited to Flask apps).
5. Use a production WSGI server (e.g., `gunicorn`) instead of Flask's built-in dev server.

---

## 7. Future Enhancement Ideas

- Photo-proof upload for task submissions with admin approval workflow
- Weekly/monthly leaderboard filters
- Email notifications (not just in-app)
- Team/village-based leaderboards and group challenges
- Mobile app (React Native) consuming a REST API version of this backend
- AI-based crop/soil health suggestions using image analysis
- Multi-language support for regional farmer accessibility

---

## 8. Sample Interview / Viva Questions

1. Why did you separate the project into `models`, `routes`, and `services`?
2. How does the app securely handle passwords? (hashing, never storing plaintext)
3. Walk through what happens end-to-end when a user clicks "Mark Done" on a task.
4. How is the streak calculated, and what edge cases does it handle?
5. How would you change the schema to support multiple admins with different permission levels?
6. Why use Flask Blueprints instead of putting every route in `app.py`?
7. How does the badge system stay extensible without needing new code for every badge?
8. What are the security risks of the current session-based auth, and how would you harden it for production?
9. How would you scale this from SQLite to a multi-user production database?
10. How does the "application factory" pattern (`create_app()`) help with testing?

---

## 9. License / Academic Use

Built as an educational final-year capstone project. Free to use, modify, and extend for coursework, hackathons, and portfolio purposes.
