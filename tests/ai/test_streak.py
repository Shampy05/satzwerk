"""The Streak calculation (learning plan L13): ISO weeks with 3+ Practice days."""

from datetime import date, timedelta

from src.ai.practice import DAYS_NEEDED, compute_streak

# A Wednesday in ISO week 2026-W49 (Mon 30 Nov – Sun 6 Dec).
TODAY = date(2026, 12, 2)
MONDAY = date(2026, 11, 30)


def week(monday: date, *weekdays: int) -> list[date]:
    """Practice days in the week starting `monday` (0 = Monday)."""
    return [monday + timedelta(days=d) for d in weekdays]


def weeks_ago(n: int) -> date:
    return MONDAY - timedelta(weeks=n)


def test_no_practice_days():
    streak = compute_streak([], TODAY)
    assert (streak.streak_weeks, streak.practice_days_this_week) == (0, 0)
    assert streak.days_needed == DAYS_NEEDED == 3


def test_a_week_with_three_practice_days_counts():
    assert compute_streak(week(weeks_ago(1), 0, 2, 4), TODAY).streak_weeks == 1


def test_a_week_with_two_practice_days_does_not_count():
    assert compute_streak(week(weeks_ago(1), 0, 2), TODAY).streak_weeks == 0


def test_the_week_in_progress_cannot_break_the_streak():
    days = [*week(weeks_ago(2), 0, 1, 2), *week(weeks_ago(1), 3, 4, 5), MONDAY]

    streak = compute_streak(days, TODAY)

    assert streak.streak_weeks == 2
    assert streak.practice_days_this_week == 1


def test_the_week_in_progress_adds_one_once_it_qualifies():
    days = [*week(weeks_ago(1), 0, 1, 2), *week(MONDAY, 0, 1, 2)]

    streak = compute_streak(days, TODAY)

    assert streak.streak_weeks == 2
    assert streak.practice_days_this_week == 3


def test_this_week_alone_is_a_streak_of_one():
    assert compute_streak(week(MONDAY, 0, 1, 2), TODAY).streak_weeks == 1


def test_a_missed_week_breaks_the_streak():
    days = [*week(weeks_ago(3), 0, 1, 2), *week(weeks_ago(1), 0, 1, 2)]
    assert compute_streak(days, TODAY).streak_weeks == 1


def test_last_week_missed_means_no_streak_whatever_came_before():
    days = [*week(weeks_ago(3), 0, 1, 2), *week(weeks_ago(2), 0, 1, 2)]
    assert compute_streak(days, TODAY).streak_weeks == 0


def test_a_day_practised_in_two_languages_is_one_practice_day():
    days = [MONDAY, MONDAY, MONDAY + timedelta(days=1)]
    assert compute_streak(days, TODAY).practice_days_this_week == 2


def test_an_iso_week_that_spans_new_year_is_one_week():
    # 2026 has 53 ISO weeks: W53 runs Mon 28 Dec 2026 – Sun 3 Jan 2027.
    days = [date(2026, 12, 29), date(2026, 12, 31), date(2027, 1, 2)]
    assert compute_streak(days, date(2027, 1, 6)).streak_weeks == 1


def test_the_streak_runs_across_the_year_boundary():
    days = [
        *week(date(2026, 12, 21), 0, 1, 2),  # 2026-W52
        *week(date(2026, 12, 28), 1, 3, 5),  # 2026-W53, into 2027
        *week(date(2027, 1, 4), 0, 1, 2),  # 2027-W01, in progress
    ]
    streak = compute_streak(days, date(2027, 1, 6))
    assert streak.streak_weeks == 3
    assert streak.practice_days_this_week == 3


def test_sunday_and_the_next_monday_are_different_weeks():
    # Sun 29 Nov closes W48; Mon 30 Nov opens W49.
    days = [date(2026, 11, 27), date(2026, 11, 28), date(2026, 11, 29)]
    assert compute_streak(days, MONDAY).streak_weeks == 1
    assert compute_streak(days, MONDAY).practice_days_this_week == 0
