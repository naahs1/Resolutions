# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    unique_days = set()
    for checkin_date, res in checkins:
        if res == resolution:
            unique_days.add(checkin_date)
    return len(unique_days)

days_done(CHECKINS, "read")


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    
    days = set()
    for checkin_date, res in checkins:
        if res == resolution:
            #print(date.fromisoformat(checkin_date))
            days.add(date.fromisoformat(checkin_date))
    if not days:
        return (0, 0)

    ordered_days = sorted(days)
    longest = 1
    current_run = 1
    for previous, current in zip(ordered_days, ordered_days[1:]):
        if current == previous + timedelta(days=1):
            current_run += 1
            longest = max(longest, current_run)
        else:
            current_run = 1

    streak_end = date.fromisoformat(today)
    if streak_end not in days:
        streak_end -= timedelta(days=1)

    current = 0
    while streak_end in days:
        current += 1
        streak_end -= timedelta(days=1)

    return (longest, current)

daily_streaks(CHECKINS, "read", "2027-01-21")

    


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    days = set()
    for checkin_date, res in checkins:
        if res == resolution:
            days.add(date.fromisoformat(checkin_date))
    if not days:
        return (0, 0)

    today = date.fromisoformat(today)
    longest = 0
    run = 0
    used_freeze = set()

    day = min(days)
    while day < today:
        month_key = (day.year, day.month)
        if day in days:
            run += 1
            longest = max(longest, run)
        elif month_key not in used_freeze:
            used_freeze.add(month_key)
        else:
            longest = max(longest, run)
            run = 0
        day += timedelta(days=1)

    if today in days:
        run += 1
        longest = max(longest, run)

    return (longest, run)


    


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    days = set()
    for checkin_date, res in checkins:
        if res == resolution:
            days.add(date.fromisoformat(checkin_date))
    if not days:
        return (0, 0)

    today = date.fromisoformat(today)

    def week_start(day):
        return day - timedelta(days=day.weekday())

    counts = {}
    for day in days:
        start = week_start(day)
        counts[start] = counts.get(start, 0) + 1

    longest = 0
    run = 0
    week = week_start(min(days))
    current_week = week_start(today)

    while week <= current_week:
        met = counts.get(week, 0) >= per_week
        if met:
            run += 1
            longest = max(longest, run)
        elif week != current_week:
            run = 0
        week += timedelta(days=7)

    return (longest, run)


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    today = date.fromisoformat(today)
    checkins = []
    bad_lines = []

    for line_number, line in enumerate(lines, start=1):
        parts = line.split(",")
        if len(parts) != 2:
            bad_lines.append(line_number)
            continue

        first = parts[0].strip()
        second = parts[1].strip().lower()

        if first.lower() == "undo":
            undo_resolution = second
            for index in range(len(checkins) - 1, -1, -1):
                if checkins[index][1] == undo_resolution:
                    del checkins[index]
                    break
            else:
                bad_lines.append(line_number)
            continue

        resolution = second
        if resolution not in goals:
            bad_lines.append(line_number)
            continue

        try:
            if "/" in first:
                date_parts = first.split("/")
                if len(date_parts) != 3 or len(date_parts[2]) != 4:
                    raise ValueError
                month, day_number, year = (int(part) for part in date_parts)
                parsed_date = date(year, month, day_number)
            else:
                date_parts = first.split("-")
                if (len(date_parts) != 3 or len(date_parts[0]) != 4
                        or len(date_parts[1]) != 2 or len(date_parts[2]) != 2):
                    raise ValueError
                parsed_date = date.fromisoformat(first)
        except ValueError:
            bad_lines.append(line_number)
            continue

        if parsed_date > today:
            bad_lines.append(line_number)
            continue

        checkins.append((parsed_date.isoformat(), resolution))

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    rows = []

    for resolution, goal in goals.items():
        days = days_done(checkins, resolution)
        if goal == "daily":
            longest, current = freeze_streaks(checkins, resolution, today)
            unit = "days"
        else:
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            unit = "weeks"
        rows.append((resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
    print(daily_streaks(CHECKINS, "read", "2027-01-21"))
    print(freeze_streaks(CHECKINS, "read", "2027-01-21"))
    print(weekly_streaks(CHECKINS, "read", 3, "2027-01-21"))
    print(clean_log(CHECKINS, GOALS, "2027-01-21"))
    print(report(CHECKINS, GOALS, "2027-01-21"))
