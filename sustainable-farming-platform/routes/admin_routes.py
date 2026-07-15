# routes/admin_routes.py
# ============================================================
# Administrator panel: manage users, tasks, and rewards, and view
# overall platform statistics. Every route here is protected by
# @admin_required, so regular farmers can never reach these pages
# even if they guess the URL directly.
# ============================================================

from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, User, Task, Reward, Submission
from routes.decorators import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@admin_required
def admin_dashboard():
    """Overview stats for the whole platform."""
    total_users = User.query.filter_by(role='farmer').count()
    total_tasks_completed = Submission.query.count()
    total_points_awarded = db.session.query(db.func.sum(User.points)).scalar() or 0
    active_tasks = Task.query.filter_by(is_active=True).count()
    active_rewards = Reward.query.filter_by(is_active=True).count()

    # Top 5 farmers - quick glance at who's most engaged.
    top_users = (
        User.query.filter_by(role='farmer')
        .order_by(User.points.desc())
        .limit(5)
        .all()
    )

    return render_template(
        'admin/admin_dashboard.html',
        total_users=total_users,
        total_tasks_completed=total_tasks_completed,
        total_points_awarded=total_points_awarded,
        active_tasks=active_tasks,
        active_rewards=active_rewards,
        top_users=top_users,
    )


# ---------------------------------------------------------
# USER MANAGEMENT
# ---------------------------------------------------------

@admin_bp.route('/users')
@admin_required
def manage_users():
    all_users = User.query.order_by(User.joined_date.desc()).all()
    return render_template('admin/manage_users.html', users=all_users)


@admin_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete an admin account.', 'error')
        return redirect(url_for('admin.manage_users'))

    db.session.delete(user)
    db.session.commit()
    flash(f"User '{user.name}' has been removed.", 'success')
    return redirect(url_for('admin.manage_users'))


# ---------------------------------------------------------
# TASK MANAGEMENT
# ---------------------------------------------------------

@admin_bp.route('/tasks')
@admin_required
def manage_tasks():
    all_tasks = Task.query.order_by(Task.category).all()
    return render_template('admin/manage_tasks.html', tasks=all_tasks)


@admin_bp.route('/tasks/add', methods=['POST'])
@admin_required
def add_task():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    category = request.form.get('category', '').strip()
    points_value = request.form.get('points_value', type=int)
    icon = request.form.get('icon', '🌱').strip() or '🌱'

    if not title or not description or not category or not points_value:
        flash('Please fill in all task fields.', 'error')
        return redirect(url_for('admin.manage_tasks'))

    new_task = Task(
        title=title,
        description=description,
        category=category,
        points_value=points_value,
        icon=icon,
    )
    db.session.add(new_task)
    db.session.commit()
    flash(f"Task '{title}' added.", 'success')
    return redirect(url_for('admin.manage_tasks'))


@admin_bp.route('/tasks/toggle/<int:task_id>', methods=['POST'])
@admin_required
def toggle_task(task_id):
    """Activates/deactivates a task instead of deleting it, so past
    submissions that reference it stay intact."""
    task = Task.query.get_or_404(task_id)
    task.is_active = not task.is_active
    db.session.commit()
    status = 'activated' if task.is_active else 'deactivated'
    flash(f"Task '{task.title}' {status}.", 'success')
    return redirect(url_for('admin.manage_tasks'))


# ---------------------------------------------------------
# REWARD MANAGEMENT
# ---------------------------------------------------------

@admin_bp.route('/rewards')
@admin_required
def manage_rewards():
    all_rewards = Reward.query.order_by(Reward.points_required).all()
    return render_template('admin/manage_rewards.html', rewards=all_rewards)


@admin_bp.route('/rewards/add', methods=['POST'])
@admin_required
def add_reward():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    points_required = request.form.get('points_required', type=int)
    stock = request.form.get('stock', type=int)
    icon = request.form.get('icon', '🎁').strip() or '🎁'

    if not name or not description or not points_required:
        flash('Please fill in all reward fields.', 'error')
        return redirect(url_for('admin.manage_rewards'))

    new_reward = Reward(
        name=name,
        description=description,
        points_required=points_required,
        stock=stock if stock is not None else -1,
        icon=icon,
    )
    db.session.add(new_reward)
    db.session.commit()
    flash(f"Reward '{name}' added.", 'success')
    return redirect(url_for('admin.manage_rewards'))


@admin_bp.route('/rewards/toggle/<int:reward_id>', methods=['POST'])
@admin_required
def toggle_reward(reward_id):
    reward = Reward.query.get_or_404(reward_id)
    reward.is_active = not reward.is_active
    db.session.commit()
    status = 'activated' if reward.is_active else 'deactivated'
    flash(f"Reward '{reward.name}' {status}.", 'success')
    return redirect(url_for('admin.manage_rewards'))
