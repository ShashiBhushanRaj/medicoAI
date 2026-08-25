import re
from datetime import date, timedelta
from typing import Optional


def parse_frequency(
    frequency: Optional[str]
) -> Optional[int]:

    if not frequency:
        return None

    text = frequency.lower().strip()

    # Common frequency patterns

    if (
        "once" in text
        or "1 time" in text
        or "one time" in text
        or "daily" in text
    ):
        return 1

    if (
        "twice" in text
        or "2 times" in text
        or "two times" in text
        or "bd" in text
    ):
        return 2

    if (
        "three times" in text
        or "3 times" in text
        or "thrice" in text
        or "tid" in text
    ):
        return 3

    if (
        "four times" in text
        or "4 times" in text
        or "qid" in text
    ):
        return 4

    # Search for patterns such as:
    # "every 8 hours"

    match = re.search(
        r"every\s+(\d+)\s*hours?",
        text
    )

    if match:

        hours = int(match.group(1))

        if hours > 0:
            return max(1, 24 // hours)

    return None


def parse_duration_days(
    duration: Optional[str]
) -> Optional[int]:

    if not duration:
        return None

    text = duration.lower().strip()

    # Example:
    # "5 days"

    match = re.search(
        r"(\d+)\s*days?",
        text
    )

    if match:
        return int(match.group(1))

    # Example:
    # "2 weeks"

    match = re.search(
        r"(\d+)\s*weeks?",
        text
    )

    if match:
        return int(match.group(1)) * 7

    # Example:
    # "1 month"

    match = re.search(
        r"(\d+)\s*months?",
        text
    )

    if match:
        return int(match.group(1)) * 30

    return None


def calculate_schedule(
    frequency: Optional[str],
    duration: Optional[str],
    start_date: Optional[date] = None
):

    doses_per_day = parse_frequency(
        frequency
    )

    duration_days = parse_duration_days(
        duration
    )

    if start_date is None:
        start_date = date.today()

    end_date = None
    total_doses = None

    if duration_days:

        end_date = (
            start_date
            + timedelta(days=duration_days - 1)
        )

    if (
        doses_per_day
        and duration_days
    ):

        total_doses = (
            doses_per_day
            * duration_days
        )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "doses_per_day": doses_per_day,
        "total_doses": total_doses,
        "duration_days": duration_days
    }