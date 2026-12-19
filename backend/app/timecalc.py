from datetime import datetime
from decimal import Decimal

from app.config import (
    BONUS_BLOCK_MINUTES,
    EVENING_BONUS_END,
    EVENING_BONUS_PERCENT,
    EVENING_BONUS_POINTS,
    EVENING_BONUS_START,
    MORNING_BONUS_END,
    MORNING_BONUS_POINTS,
    MORNING_BONUS_START,
    NIGHT_BONUS_PERCENT,
    TIME_FORMAT,
)


def recommended_shift(
    planned_start: str,
    planned_end: str,
    latest_child_time: str,
) -> str | None:

    if latest_child_time >= planned_end:
        return None

    planned_duration = duration(
        planned_start,
        planned_end,
    )

    latest = to_minutes(latest_child_time)

    new_start = latest - planned_duration

    hours = new_start // 60
    mins = new_start % 60

    start_str = f"{hours:02d}:{mins:02d}"

    return f"{start_str}-{latest_child_time}"


def overlap_minutes(
    start: str,
    end: str,
    period_start: str,
    period_end: str,
) -> int:

    work_start = datetime.strptime(start, TIME_FORMAT)
    work_end = datetime.strptime(end, TIME_FORMAT)

    bonus_start = datetime.strptime(period_start, TIME_FORMAT)
    bonus_end = datetime.strptime(period_end, TIME_FORMAT)

    overlap_start = max(work_start, bonus_start)
    overlap_end = min(work_end, bonus_end)

    if overlap_end <= overlap_start:
        return 0

    return int((overlap_end - overlap_start).total_seconds() // 60)


def morning_bonus(actual_start: str, actual_end: str) -> int:
    minutes = overlap_minutes(
        actual_start,
        actual_end,
        MORNING_BONUS_START,
        MORNING_BONUS_END,
    )
    completed_blocks = minutes // BONUS_BLOCK_MINUTES
    return completed_blocks * MORNING_BONUS_POINTS


def evening_minutes(actual_start: str, actual_end: str) -> int:
    return overlap_minutes(
        actual_start,
        actual_end,
        EVENING_BONUS_START,
        EVENING_BONUS_END,
    )


def night_minutes(actual_start: str, actual_end: str) -> int:
    early = overlap_minutes(actual_start, actual_end, "00:00", MORNING_BONUS_END)

    if actual_end <= EVENING_BONUS_END:
        return early

    late = overlap_minutes(actual_start, actual_end, EVENING_BONUS_END, actual_end)
    return early + late


def evening_bonus(actual_start: str, actual_end: str) -> int:
    # minutes = overlap_minutes(
    #     actual_start,
    #     actual_end,
    #     EVENING_BONUS_START,
    #     EVENING_BONUS_END,
    # )
    minutes = evening_minutes(actual_start, actual_end)
    completed_blocks = minutes // BONUS_BLOCK_MINUTES
    return completed_blocks * EVENING_BONUS_POINTS


def evening_compensation_exact(evening_minutes: int) -> Decimal:
    return Decimal(evening_minutes) * Decimal(EVENING_BONUS_PERCENT) / Decimal(100)


def night_compensation_exact(minutes: int) -> Decimal:
    return Decimal(minutes) * Decimal(NIGHT_BONUS_PERCENT) / Decimal(100)


def night_compensation(minutes: int) -> int:
    return int(night_compensation_exact(minutes))


def evening_compensation(evening_minutes: int) -> int:
    return int(evening_compensation_exact(evening_minutes))


def to_minutes(t: str) -> int:
    h, m = map(int, t.split(":"))
    return h * 60 + m


def shift_difference(
    planned_start: str, planned_end: str, actual_start: str, actual_end: str
) -> int:
    planned = duration(planned_start, planned_end)
    actual = duration(actual_start, actual_end)
    return actual - planned


def format_minutes(minutes: int) -> str:
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m"


def duration(start: str, end: str) -> int:
    start_dt = datetime.strptime(start, TIME_FORMAT)
    end_dt = datetime.strptime(end, TIME_FORMAT)
    return int((end_dt - start_dt).total_seconds() // 60)
