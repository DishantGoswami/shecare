from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    avg_cycle_length = db.Column(db.Integer, default=28)
    avg_period_length = db.Column(db.Integer, default=5)
    date_of_birth = db.Column(db.Date, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cycle_logs = db.relationship("CycleLog", backref="user", cascade="all, delete-orphan")
    symptoms = db.relationship("DailySymptom", backref="user", cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)


class CycleLog(db.Model):
    __tablename__ = "cycle_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    period_start_date = db.Column(db.Date, nullable=False)
    period_end_date = db.Column(db.Date, nullable=True)
    cycle_length_days = db.Column(db.Integer, nullable=True)
    flow_intensity = db.Column(db.String(10), nullable=True)  # Light / Medium / Heavy
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class DailySymptom(db.Model):
    __tablename__ = "daily_symptoms"
    __table_args__ = (db.UniqueConstraint("user_id", "log_date", name="uq_user_day"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    log_date = db.Column(db.Date, nullable=False)
    flow_intensity = db.Column(db.String(10), nullable=True)  # None/Light/Medium/Heavy
    pain_level = db.Column(db.Integer, nullable=True)          # 0-10
    mood = db.Column(db.String(20), nullable=True)
    symptoms = db.Column(db.Text, nullable=True)                # comma-separated tags
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
