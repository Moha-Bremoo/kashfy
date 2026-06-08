"""
calendar_engine.py
------------------
Module A: Date Filtering Engine

Filtering pipeline:
  1. Generate every day in the requested month.
  2. Remove Saudi weekends: Friday (weekday 4) and Saturday (weekday 5).
  3. Remove dates that fall within any university holiday range.
     Holiday ranges can be supplied two ways:
       a) `holiday_ranges` — an in-memory list of (start, end) date tuples
          passed directly from the UI (used when the calendar is an image/PDF).
       b) `calendar_json_path` — path to a JSON file (optional, used if present).
     Both sources are combined if provided.
"""

import json
import calendar
from datetime import date
from pathlib import Path


# ─────────────────────────────────────────────────────────────
# Arabic locale helpers
# ─────────────────────────────────────────────────────────────

ARABIC_WEEKDAY_NAMES = {
    0: "الاثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",   # Friday  — Saudi weekend
    5: "السبت",    # Saturday — Saudi weekend
    6: "الأحد",
}

ARABIC_MONTH_NAMES = {
    1:  "يناير",
    2:  "فبراير",
    3:  "مارس",
    4:  "أبريل",
    5:  "مايو",
    6:  "يونيو",
    7:  "يوليو",
    8:  "أغسطس",
    9:  "سبتمبر",
    10: "أكتوبر",
    11: "نوفمبر",
    12: "ديسمبر",
}


def format_date_arabic(d: date) -> str:
    """
    Return a human-readable Arabic label for a date.
    Example: "الأحد، 05 أكتوبر"
    """
    return f"{ARABIC_WEEKDAY_NAMES[d.weekday()]}، {d.day:02d} {ARABIC_MONTH_NAMES[d.month]}"


# ─────────────────────────────────────────────────────────────
# JSON holiday loader (optional)
# ─────────────────────────────────────────────────────────────

def _load_holiday_ranges_from_json(json_path: Path) -> list[tuple[date, date]]:
    """
    Parse university_calendar.json → list of (start, end) date tuples.
    Returns [] if the file is missing or malformed.
    """
    if not json_path or not json_path.exists():
        return []
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

    ranges: list[tuple[date, date]] = []
    for entry in data.get("off_days", []):
        try:
            start = date.fromisoformat(entry["start"])
            end   = date.fromisoformat(entry["end"])
            ranges.append((start, end))
        except (KeyError, ValueError):
            continue
    return ranges


# ─────────────────────────────────────────────────────────────
# Core filter
# ─────────────────────────────────────────────────────────────

def _is_holiday(d: date, holiday_ranges: list[tuple[date, date]]) -> bool:
    return any(start <= d <= end for start, end in holiday_ranges)


# ─────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────

def get_working_days(
    year: int,
    month: int,
    *,
    holiday_ranges: list[tuple[date, date]] | None = None,
    calendar_json_path: Path | None = None,
) -> list[date]:
    """
    Return the ordered list of valid working days for the given year/month.

    Parameters
    ----------
    year               : four-digit year
    month              : month number 1–12
    holiday_ranges     : in-memory list of (start, end) date tuples supplied
                         directly from the UI (e.g. read from an image/PDF
                         calendar by the user and typed in manually).
    calendar_json_path : optional path to university_calendar.json.
                         If None and the default file exists, it is used.

    Both sources are merged — supply either, both, or neither.
    """
    # ── Resolve JSON path ─────────────────────────────────────────────
    if calendar_json_path is None:
        default_json = Path(__file__).resolve().parent.parent / "data" / "university_calendar.json"
        calendar_json_path = default_json if default_json.exists() else None

    # ── Merge holiday ranges from both sources ────────────────────────
    all_ranges: list[tuple[date, date]] = []
    all_ranges.extend(_load_holiday_ranges_from_json(calendar_json_path))
    if holiday_ranges:
        all_ranges.extend(holiday_ranges)

    # ── Step 1: All days in the month ────────────────────────────────
    _, days_in_month = calendar.monthrange(year, month)
    all_days = [date(year, month, d) for d in range(1, days_in_month + 1)]

    # ── Step 2: Remove Saudi weekends (Fri=4, Sat=5) ─────────────────
    working = [d for d in all_days if d.weekday() not in {4, 5}]

    # ── Step 3: Remove holiday dates ─────────────────────────────────
    working = [d for d in working if not _is_holiday(d, all_ranges)]

    return working
