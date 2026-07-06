"""
cycle_logic.py
================
All the date-math for the Period Tracker lives here, isolated from Flask
routes so it can be unit-tested on its own.

Core medical assumptions (standard, textbook approximations — not diagnostic):
- Ovulation happens ~14 days BEFORE the next period starts (luteal phase is
  fairly fixed at ~14 days), regardless of total cycle length.
- The fertile window is the 5 days before ovulation + ovulation day itself
  (sperm can survive ~5 days; the egg survives ~24h) = 6 day window.
- Cycle phases (for the nutrition/food guide):
    Menstrual   : day 1 -> end of period (avg_period_length)
    Follicular  : end of period -> ovulation day (exclusive)
    Ovulatory   : ovulation day -3 to ovulation day +1  (roughly)
    Luteal      : day after ovulatory window -> end of cycle
"""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass
class CyclePrediction:
    last_period_start: date
    cycle_length: int
    period_length: int

    next_period_start: date
    next_period_end: date
    ovulation_day: date
    fertile_window_start: date
    fertile_window_end: date
    current_phase: str
    current_cycle_day: int


def calculate_cycle(
    last_period_start: date,
    cycle_length: int = 28,
    period_length: int = 5,
    today: date | None = None,
) -> CyclePrediction:
    """
    Given the first day of the last period + average cycle length,
    return every derived prediction the UI needs.
    """
    if today is None:
        today = date.today()

    # --- roll forward in case the "last period" is more than one cycle ago ---
    # e.g. if it's been 40 days and cycle_length is 28, the "true" last start
    # for prediction purposes is last_period_start + 28 (one full cycle later),
    # so predictions always point to the *next upcoming* period, not a past one.
    next_start = last_period_start + timedelta(days=cycle_length)
    while next_start <= today:
        next_start += timedelta(days=cycle_length)

    # the cycle currently in progress started one cycle_length before next_start
    current_cycle_start = next_start - timedelta(days=cycle_length)

    next_period_start = next_start
    next_period_end = next_period_start + timedelta(days=period_length - 1)

    # Ovulation = 14 days before the NEXT period starts (luteal phase ~14 days)
    ovulation_day = next_period_start - timedelta(days=14)

    fertile_window_start = ovulation_day - timedelta(days=5)
    fertile_window_end = ovulation_day + timedelta(days=1)

    current_cycle_day = (today - current_cycle_start).days + 1  # 1-indexed

    current_phase = _phase_for_day(
        current_cycle_day, period_length, cycle_length, ovulation_day, current_cycle_start
    )

    return CyclePrediction(
        last_period_start=last_period_start,
        cycle_length=cycle_length,
        period_length=period_length,
        next_period_start=next_period_start,
        next_period_end=next_period_end,
        ovulation_day=ovulation_day,
        fertile_window_start=fertile_window_start,
        fertile_window_end=fertile_window_end,
        current_phase=current_phase,
        current_cycle_day=current_cycle_day,
    )


def _phase_for_day(cycle_day, period_length, cycle_length, ovulation_day, cycle_start) -> str:
    ovulation_cycle_day = (ovulation_day - cycle_start).days + 1

    if cycle_day <= period_length:
        return "Menstrual"
    if cycle_day < ovulation_cycle_day - 3:
        return "Follicular"
    if ovulation_cycle_day - 3 <= cycle_day <= ovulation_cycle_day + 1:
        return "Ovulatory"
    return "Luteal"


def rolling_average_cycle_length(period_start_dates: list[date], fallback: int = 28) -> int:
    """
    Given a list of historical period start dates (most recent last),
    compute the average number of days between consecutive starts.
    Falls back to `fallback` if fewer than 2 data points exist.
    """
    if len(period_start_dates) < 2:
        return fallback

    dates_sorted = sorted(period_start_dates)
    gaps = [
        (dates_sorted[i + 1] - dates_sorted[i]).days
        for i in range(len(dates_sorted) - 1)
    ]
    # Ignore obviously invalid gaps (e.g. < 15 or > 60 days = logging error)
    valid_gaps = [g for g in gaps if 15 <= g <= 60]
    if not valid_gaps:
        return fallback

    return round(sum(valid_gaps) / len(valid_gaps))


def build_calendar_events(prediction: CyclePrediction, past_periods: list[dict]) -> list[dict]:
    """
    Produces a list of calendar event dicts consumable directly by the
    frontend (FullCalendar-style: {title, start, end, color, type}).
    past_periods: [{ "start": date, "end": date }, ...]
    """
    events = []

    for p in past_periods:
        events.append({
            "title": "Period",
            "start": p["start"].isoformat(),
            "end": (p["end"] + timedelta(days=1)).isoformat() if p.get("end") else p["start"].isoformat(),
            "type": "period-past",
        })

    events.append({
        "title": "Predicted Period",
        "start": prediction.next_period_start.isoformat(),
        "end": (prediction.next_period_end + timedelta(days=1)).isoformat(),
        "type": "period-predicted",
    })

    events.append({
        "title": "Fertile Window",
        "start": prediction.fertile_window_start.isoformat(),
        "end": (prediction.fertile_window_end + timedelta(days=1)).isoformat(),
        "type": "fertile-window",
    })

    events.append({
        "title": "Ovulation Day",
        "start": prediction.ovulation_day.isoformat(),
        "end": prediction.ovulation_day.isoformat(),
        "type": "ovulation",
    })

    return events
