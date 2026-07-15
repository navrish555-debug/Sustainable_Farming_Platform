# routes/reward_routes.py
# ============================================================
# Lets farmers spend earned points on rewards, and shows their
# profile page (stats, badges, redemption history).
# ============================================================

from flask import Blueprint, render_template, redirect, url_for, session, flash
from models import db, User, Reward, RewardRedemption, UserBadge
from routes.decorators import login_required
from services.notification_service import create_notification

reward_bp = Blueprint('reward', __name__, url_prefix='/rewards')


@reward_bp.route('/')
@login_required
def reward_list():
    user = User.query.get(session['user_id'])
    all_rewards = Reward.query.filter_by(is_active=True).order_by(Reward.points_required).all()
    return render_template('dashboard/rewards.html', rewards=all_rewards, user=user)


@reward_bp.route('/redeem/<int:reward_id>', methods=['POST'])
@login_required
def redeem_reward(reward_id):
    user = User.query.get(session['user_id'])
    reward = Reward.query.get_or_404(reward_id)

    # --- Validate before spending any points ---
    if user.points < reward.points_required:
        flash(f"You need {reward.points_required - user.points} more points to redeem this.", 'error')
        return redirect(url_for('reward.reward_list'))

    if reward.stock == 0:
        flash('This reward is currently out of stock.', 'error')
        return redirect(url_for('reward.reward_list'))

    # --- Process the redemption ---
    user.points -= reward.points_required
    if reward.stock > 0:  # -1 means unlimited, so we only decrement real stock
        reward.stock -= 1

    redemption = RewardRedemption(
        user_id=user.id,
        reward_id=reward.id,
        points_spent=reward.points_required,
    )
    db.session.add(redemption)

    create_notification(user.id, f"Redeemed reward: {reward.name}!", icon=reward.icon)
    db.session.commit()

    flash(f"You redeemed '{reward.name}'! Enjoy.", 'success')
    return redirect(url_for('reward.reward_list'))


@reward_bp.route('/profile')
@login_required
def profile():
    user = User.query.get(session['user_id'])

    earned_badges = UserBadge.query.filter_by(user_id=user.id).all()
    redemption_history = (
        RewardRedemption.query
        .filter_by(user_id=user.id)
        .order_by(RewardRedemption.redeemed_date.desc())
        .all()
    )

    return render_template(
        'dashboard/profile.html',
        user=user,
        earned_badges=earned_badges,
        redemption_history=redemption_history,
    )
