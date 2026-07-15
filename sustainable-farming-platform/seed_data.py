# seed_data.py
# ============================================================
# Run this ONCE after your first "python app.py" to populate the
# database with sample tasks, badges, rewards, and a ready-to-use
# admin account, so you have real data to demo instead of a blank app.
#
# Usage:
#   python seed_data.py
# ============================================================

from app import create_app
from models import db, User, Task, Badge, Reward

app = create_app()

with app.app_context():

    # --- Admin account ---
    if not User.query.filter_by(email='admin@farmplatform.com').first():
        admin = User(name='Platform Admin', email='admin@farmplatform.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        print("Created admin account -> admin@farmplatform.com / admin123")

    # --- Demo farmer account ---
    if not User.query.filter_by(email='farmer@example.com').first():
        farmer = User(name='Demo Farmer', email='farmer@example.com', role='farmer')
        farmer.set_password('farmer123')
        db.session.add(farmer)
        print("Created demo farmer -> farmer@example.com / farmer123")

    # --- Sample sustainable farming tasks ---
    sample_tasks = [
        ('Plant a Tree', 'Plant one native or fruit-bearing tree on your land.', 'Planting', 30, '🌳'),
        ('Practice Crop Rotation', 'Rotate crops this season to preserve soil nutrients.', 'Soil Health', 25, '🔄'),
        ('Prepare Compost', 'Set up or maintain a compost pit using farm/kitchen waste.', 'Waste Management', 20, '🪱'),
        ('Install Drip Irrigation', 'Set up drip irrigation for at least one field section.', 'Water Management', 35, '💧'),
        ('Harvest Rainwater', 'Build or maintain a rainwater harvesting structure.', 'Water Management', 30, '🌧️'),
        ('Reduce Chemical Fertilizer', 'Replace chemical fertilizer with organic alternatives for a plot.', 'Organic Farming', 25, '🌾'),
        ('Organic Pest Control', 'Use natural pest control methods instead of pesticides.', 'Organic Farming', 20, '🐞'),
        ('Segregate Farm Waste', 'Separate biodegradable and non-biodegradable farm waste.', 'Waste Management', 15, '♻️'),
        ('Mulching', 'Apply mulch to retain soil moisture and suppress weeds.', 'Soil Health', 15, '🍂'),
        ('Cover Cropping', 'Plant a cover crop to prevent soil erosion.', 'Soil Health', 20, '🌿'),
    ]
    for title, desc, category, points, icon in sample_tasks:
        if not Task.query.filter_by(title=title).first():
            db.session.add(Task(title=title, description=desc, category=category, points_value=points, icon=icon))

    # --- Sample badges ---
    sample_badges = [
        ('First Steps', 'Complete your very first sustainable task.', '🌱', 'total_tasks:1'),
        ('Dedicated Farmer', 'Complete 10 sustainable tasks.', '🚜', 'total_tasks:10'),
        ('Tree Planter', 'Complete 5 planting tasks.', '🌳', 'category_count:Planting:5'),
        ('Water Guardian', 'Complete 5 water management tasks.', '💧', 'category_count:Water Management:5'),
        ('Consistency Champion', 'Reach a 7-day activity streak.', '🔥', 'streak:7'),
        ('Rising Star', 'Earn 500 total points.', '⭐', 'points:500'),
    ]
    for name, desc, icon, criteria in sample_badges:
        if not Badge.query.filter_by(name=name).first():
            db.session.add(Badge(name=name, description=desc, icon=icon, criteria=criteria))

    # --- Sample rewards ---
    sample_rewards = [
        ('Discount on Organic Seeds', '10% off your next organic seed purchase.', 100, -1, '🌾'),
        ('Free Soil Testing Kit', 'A complimentary soil testing kit delivered to you.', 250, 20, '🧪'),
        ('Irrigation Equipment Voucher', 'Voucher toward drip irrigation equipment.', 500, 10, '💧'),
        ('Certified Sustainable Farmer Badge', 'Official certificate recognizing your practices.', 1000, -1, '🏆'),
    ]
    for name, desc, points, stock, icon in sample_rewards:
        if not Reward.query.filter_by(name=name).first():
            db.session.add(Reward(name=name, description=desc, points_required=points, stock=stock, icon=icon))

    db.session.commit()
    print("Sample data seeded successfully.")
