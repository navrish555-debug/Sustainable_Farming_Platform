# services/gamification_engine.py
# ============================================================
# THE CORE GAME LOGIC OF THE PLATFORM.
#
# Whenever a user completes a task, this file decides:
#   1. How many points they earn
#   2. Whether their streak continues, resets, or starts
#   3. Whether they've leveled up
#   4. Whether they've unlocked any new badges
#   5. What notifications to send them about all of the above
#
# Keeping ALL of this logic in one dedicated file (instead of scattering
# it across route functions) is what makes this a "service" - routes
# stay thin (just handle web requests) and this file owns the actual
# business rules, which makes the rules easy to find, test, and change.
# ============================================================

from datetime import date, timedelta
from models import db, Badge, UserBadge, Submission
from services.notification_service import create_notification

POINTS_PER_LEVEL = 500


def process_task_completion(user, task):
    """
    Runs the full gamification pipeline when a user completes a task.

    This is the single entry point the routes call - it orchestrates
    the smaller helper functions below in the correct order:
    points -> streak -> level -> badges.

    Returns a dict summary (used to show a friendly confirmation message
    on the dashboard, e.g. "+20 points! Level up! New badge unlocked!").
    """
    summary = {
        'points_awarded': task.points_value,
        'leveled_up': False,
        'new_level': user.level,
        'streak_count': user.streak_count,
        'new_badges': [],
    }

    # --- 1. Award points ---
    user.points += task.points_value

    # --- 2. Update streak ---
    streak_result = _update_streak(user)
    summary['streak_count'] = streak_result

    # --- 3. Check for level up ---
    old_level = user.level
    new_level = (user.points // POINTS_PER_LEVEL) + 1
    if new_level > old_level:
        user.level = new_level
        summary['leveled_up'] = True
        summary['new_level'] = new_level
        create_notification(
            user.id,
            f"Congratulations! You reached Level {new_level}!",
            icon='⭐'
        )

    # --- 4. Check for newly unlocked badges ---
    newly_earned = _check_and_award_badges(user)
    summary['new_badges'] = newly_earned

    # --- 5. Standard task-completion notification ---
    create_notification(
        user.id,
        f"You earned {task.points_value} points for '{task.title}'!",
        icon=task.icon
    )

    return summary


def _update_streak(user):
    """
    Updates the user's consecutive-activity streak.

    Rule:
      - If the user's last activity was YESTERDAY -> streak continues (+1)
      - If the user's last activity was TODAY already -> streak unchanged
        (completing multiple tasks in one day doesn't inflate the streak)
      - Otherwise (missed a day, or first-ever activity) -> streak resets to 1
    """
    today = date.today()

    if user.last_activity_date == today:
        pass  # already logged activity today, streak stays the same
    elif user.last_activity_date == today - timedelta(days=1):
        user.streak_count += 1
    else:
        user.streak_count = 1  # streak broken or brand new user

    user.last_activity_date = today
    return user.streak_count


def _check_and_award_badges(user):
    """
    Compares the user's current stats against every badge's criteria
    string and awards any badge they've newly qualified for.

    Supported criteria formats (kept intentionally simple so an admin
    could add new badges via the admin panel without needing new code):
      'total_tasks:N'        -> complete N tasks total
      'category_count:X:N'   -> complete N tasks in category X
      'streak:N'              -> reach a streak of N consecutive days
      'points:N'               -> reach N total points
    """
    already_earned_ids = {ub.badge_id for ub in user.badges}
    all_badges = Badge.query.all()
    newly_earned = []

    for badge in all_badges:
        if badge.id in already_earned_ids:
            continue  # already has this one

        if _meets_criteria(user, badge.criteria):
            db.session.add(UserBadge(user_id=user.id, badge_id=badge.id))
            create_notification(
                user.id,
                f"New badge unlocked: {badge.name}!",
                icon=badge.icon
            )
            newly_earned.append(badge)

    return newly_earned


def _meets_criteria(user, criteria_string):
    """Parses and evaluates one badge's criteria string against a user."""
    parts = criteria_string.split(':')
    rule_type = parts[0]

    if rule_type == 'total_tasks':
        required = int(parts[1])
        completed = Submission.query.filter_by(user_id=user.id).count()
        return completed >= required

    elif rule_type == 'category_count':
        category, required = parts[1], int(parts[2])
        completed = (
            Submission.query
            .join(Submission.task)
            .filter(Submission.user_id == user.id)
            .filter_by(category=category)
            .count()
        )
        return completed >= required

    elif rule_type == 'streak':
        required = int(parts[1])
        return user.streak_count >= required

    elif rule_type == 'points':
        required = int(parts[1])
        return user.points >= required

    return False
