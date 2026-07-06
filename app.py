from datetime import datetime, date

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)

from config import Config
from models import db, User, CycleLog, DailySymptom
from cycle_logic import calculate_cycle, rolling_average_cycle_length, build_calendar_events
from health_content import get_phase_content, get_pain_relief

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------------------------------------------------------
# AUTH
# ---------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
            return redirect(url_for("register"))

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        return redirect(url_for("onboarding"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# ---------------------------------------------------------------------
# ONBOARDING — first-time cycle setup (last period date + avg cycle length)
# ---------------------------------------------------------------------
@app.route("/onboarding", methods=["GET", "POST"])
@login_required
def onboarding():
    if request.method == "POST":
        last_period = datetime.strptime(request.form["last_period_date"], "%Y-%m-%d").date()
        cycle_length = int(request.form.get("cycle_length", 28))
        period_length = int(request.form.get("period_length", 5))

        current_user.avg_cycle_length = cycle_length
        current_user.avg_period_length = period_length

        log = CycleLog(user_id=current_user.id, period_start_date=last_period)
        db.session.add(log)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("onboarding.html")


# ---------------------------------------------------------------------
# DASHBOARD — the main hub: prediction summary + phase-based food guide
# ---------------------------------------------------------------------
@app.route("/")
@app.route("/dashboard")
@login_required
def dashboard():
    last_log = (
        CycleLog.query.filter_by(user_id=current_user.id)
        .order_by(CycleLog.period_start_date.desc())
        .first()
    )
    if not last_log:
        return redirect(url_for("onboarding"))

    # recompute average cycle length from history if enough data exists
    history = [c.period_start_date for c in CycleLog.query.filter_by(user_id=current_user.id)]
    smart_avg = rolling_average_cycle_length(history, fallback=current_user.avg_cycle_length)

    prediction = calculate_cycle(
        last_period_start=last_log.period_start_date,
        cycle_length=smart_avg,
        period_length=current_user.avg_period_length,
    )

    phase_content = get_phase_content(prediction.current_phase)

    # check today's symptom log for pain-triggered relief content
    today_log = DailySymptom.query.filter_by(user_id=current_user.id, log_date=date.today()).first()
    show_pain_relief = bool(today_log and (today_log.pain_level or 0) >= 6)
    pain_relief = get_pain_relief() if show_pain_relief else None

    days_until_next_period = (prediction.next_period_start - date.today()).days

    return render_template(
        "dashboard.html",
        prediction=prediction,
        phase_content=phase_content,
        show_pain_relief=show_pain_relief,
        pain_relief=pain_relief,
        today_log=today_log,
        days_until_next_period=days_until_next_period,
    )


# ---------------------------------------------------------------------
# CALENDAR — interactive calendar view + JSON events feed
# ---------------------------------------------------------------------
@app.route("/calendar")
@login_required
def calendar_view():
    return render_template("calendar.html")


@app.route("/api/calendar-events")
@login_required
def calendar_events():
    logs = CycleLog.query.filter_by(user_id=current_user.id).order_by(CycleLog.period_start_date).all()
    if not logs:
        return jsonify([])

    last_log = logs[-1]
    history = [c.period_start_date for c in logs]
    smart_avg = rolling_average_cycle_length(history, fallback=current_user.avg_cycle_length)

    prediction = calculate_cycle(
        last_period_start=last_log.period_start_date,
        cycle_length=smart_avg,
        period_length=current_user.avg_period_length,
    )

    past_periods = [{"start": c.period_start_date, "end": c.period_end_date} for c in logs]
    events = build_calendar_events(prediction, past_periods)

    # overlay symptom-logged days as small markers
    symptoms = DailySymptom.query.filter_by(user_id=current_user.id).all()
    for s in symptoms:
        events.append({
            "title": "Symptoms logged",
            "start": s.log_date.isoformat(),
            "end": s.log_date.isoformat(),
            "type": "symptom-marker",
        })

    return jsonify(events)


# ---------------------------------------------------------------------
# SYMPTOM LOGGING (AJAX from the calendar day-click modal)
# ---------------------------------------------------------------------
@app.route("/api/log-symptom", methods=["POST"])
@login_required
def log_symptom():
    data = request.get_json()
    log_date = datetime.strptime(data["date"], "%Y-%m-%d").date()

    entry = DailySymptom.query.filter_by(user_id=current_user.id, log_date=log_date).first()
    if not entry:
        entry = DailySymptom(user_id=current_user.id, log_date=log_date)
        db.session.add(entry)

    entry.flow_intensity = data.get("flow_intensity")
    entry.pain_level = data.get("pain_level")
    entry.mood = data.get("mood")
    entry.symptoms = ",".join(data.get("symptoms", []))
    entry.notes = data.get("notes")

    db.session.commit()
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
