# services/notification_service.py
# ============================================================
# Small helper service dedicated to creating notifications.
# Pulling this into its own function (instead of writing
# "db.session.add(Notification(...))" everywhere) means every part
# of the app creates notifications the exact same, consistent way.
# ============================================================

from models import db, Notification


def create_notification(user_id, message, icon='🔔'):
    """
    Creates a new notification for a user.

    Note: this function does NOT call db.session.commit(). This is
    intentional - it lets the calling code (e.g. the gamification engine)
    bundle multiple database changes (points update + notification +
    badge award) into a single commit, which is both faster and safer
    (if something fails partway through, nothing gets half-saved).
    """
    notification = Notification(user_id=user_id, message=message, icon=icon)
    db.session.add(notification)
    return notification
