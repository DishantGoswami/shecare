# 🌸 Bloom & Cycle — Period Tracker & Women's Health App

A private, pastel-themed period tracker built with Flask + SQLite + Tailwind CSS.

## Folder structure

```
period_tracker/
├── app.py                  # Flask routes (auth, dashboard, calendar, API)
├── config.py                # App configuration (secret key, DB URI)
├── models.py                 # SQLAlchemy models: User, CycleLog, DailySymptom
├── cycle_logic.py             # Core date-math: predictions, phases, calendar events
├── health_content.py           # Nutrition guide + pain relief content
├── schema.sql                   # Raw SQL schema (reference / MySQL migration)
├── requirements.txt
├── instance/
│   └── bloom.db              # SQLite database (auto-created on first run)
├── static/
│   ├── css/style.css          # Calendar day styling, pastel theme extras
│   └── js/calendar.js          # Calendar rendering + symptom modal logic
└── templates/
    ├── base.html               # Shared layout, nav, Tailwind config
    ├── login.html
    ├── register.html
    ├── onboarding.html          # First-time cycle setup form
    ├── dashboard.html            # Predictions + phase nutrition + pain relief
    └── calendar.html              # Interactive calendar + symptom modal
```

## Setup

```bash
cd period_tracker
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Visit `http://127.0.0.1:5000`. The SQLite database is created automatically
in `instance/bloom.db` on first run.

To switch to MySQL, install `pymysql` and set:
```bash
export DATABASE_URL="mysql+pymysql://user:password@localhost/bloom_db"
```
then run the statements in `schema.sql` against that database (adjust
`AUTOINCREMENT` → `AUTO_INCREMENT`, `DATETIME DEFAULT CURRENT_TIMESTAMP`
works the same in modern MySQL).

## How the prediction logic works

See `cycle_logic.py::calculate_cycle()`. In short:

1. **Next period** = last period start + average cycle length (rolled
   forward if the stored date is stale).
2. **Ovulation day** = next period start − 14 days (the luteal phase is
   biologically the more fixed part of the cycle, ~14 days, regardless of
   total cycle length — this is why ovulation is calculated backward from
   the *next* period rather than forward from the last one).
3. **Fertile window** = 5 days before ovulation → 1 day after (sperm
   survive ~5 days, the egg ~24h).
4. **Smart average**: once 2+ historical periods are logged,
   `rolling_average_cycle_length()` recalculates the cycle length from
   real data instead of the static default, so predictions improve over time.

## Privacy notes baked into the design

- Passwords are hashed with Werkzeug's `generate_password_hash` — never
  stored in plain text.
- Session cookies are `HttpOnly` and `SameSite=Lax` by default (flip
  `SESSION_COOKIE_SECURE` on once deployed behind HTTPS).
- All cycle/symptom data is scoped to `user_id` with cascading deletes,
  so removing an account removes all associated health data.
- No third-party analytics or trackers included by design — add them
  deliberately and disclose them if you do.

## Extending it

- Swap the emoji icons for an icon set like Lucide if you want a more
  polished look.
- Add a "export my data" / "delete my account" route — important for a
  health app handling sensitive data.
- The pain-relief trigger currently fires at `pain_level >= 6`; tune this
  threshold in `app.py::dashboard()`.
