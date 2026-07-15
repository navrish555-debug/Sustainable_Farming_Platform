# models/reward.py
# ============================================================
# Defines Reward (things users can redeem points for) and
# RewardRedemption (a record that a user redeemed one).
# ============================================================

from models import db


class Reward(db.Model):
    """One item/discount/perk that can be redeemed using earned points."""
    __tablename__ = 'rewards'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    points_required = db.Column(db.Integer, nullable=False)

    # -1 means unlimited stock. Any other number is decremented on redeem.
    stock = db.Column(db.Integer, nullable=False, default=-1)
    icon = db.Column(db.String(10), nullable=False, default='🎁')
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    redemptions = db.relationship('RewardRedemption', backref='reward', lazy=True)

    def __repr__(self):
        return f'<Reward {self.name}>'


class RewardRedemption(db.Model):
    """Records that a user spent points to redeem a specific reward."""
    __tablename__ = 'reward_redemptions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reward_id = db.Column(db.Integer, db.ForeignKey('rewards.id'), nullable=False)
    points_spent = db.Column(db.Integer, nullable=False)
    redeemed_date = db.Column(db.DateTime, server_default=db.func.now())
