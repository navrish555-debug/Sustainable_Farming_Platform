# routes/task_routes.py
# ============================================================
# Lets farmers browse available sustainable farming tasks and
# mark them as done (a simple checkbox submission, as requested -
# no photo upload). Marking a task done is what triggers the
# gamification engine.
# ============================================================

from flask import Blueprint, render_template, redirect, url_for, session, flash
from models import db, User, Task, Submission
from routes.decorators import login_required
from services.gamification_engine import process_task_completion

task_bp = Blueprint('task', __name__, url_prefix='/tasks')


@task_bp.route('/')
@login_required
def task_list():
    """Shows every active task, grouped so the template can organize
    them by category, and marks which ones this user already completed
    today (so they don't accidentally double-submit the same day)."""

    user = User.query.get(session['user_id'])
    all_tasks = Task.query.filter_by(is_active=True).order_by(Task.category).all()

    completed_task_ids = {
        s.task_id for s in Submission.query.filter_by(user_id=user.id).all()
    }

    return render_template(
        'dashboard/tasks.html',
        tasks=all_tasks,
        completed_task_ids=completed_task_ids,
        user=user,
    )


@task_bp.route('/complete/<int:task_id>', methods=['POST'])
@login_required
def complete_task(task_id):
    """Marks a task as completed and runs the gamification pipeline."""

    user = User.query.get(session['user_id'])
    task = Task.query.get_or_404(task_id)

    submission = Submission(
        user_id=user.id,
        task_id=task.id,
        status='approved',
        points_awarded=task.points_value,
    )
    db.session.add(submission)

    # Hand off to the gamification engine - it updates points, streak,
    # level, and badges, and queues up any notifications.
    summary = process_task_completion(user, task)

    db.session.commit()

    # Build a friendly flash message summarizing everything that happened.
    message = f"'{task.title}' completed! +{summary['points_awarded']} points."
    if summary['leveled_up']:
        message += f" You've reached Level {summary['new_level']}!"
    if summary['new_badges']:
        badge_names = ', '.join(b.name for b in summary['new_badges'])
        message += f" New badge(s) unlocked: {badge_names}!"

    flash(message, 'success')
    return redirect(url_for('task.task_list'))
