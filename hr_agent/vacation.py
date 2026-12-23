from datetime import date

DAYS_PER_YEAR = 25


def can_see(user, person):
    """You can see your own data and the data of people who report to you."""
    return person["id"] == user["id"] or person["manager_id"] == user["id"]


def days_left(person, today):
    start = date.fromisoformat(person["start_date"])
    allowance = DAYS_PER_YEAR
    if start.year == today.year:
        months = 13 - start.month
        allowance = round(DAYS_PER_YEAR * months / 12 * 2) / 2  # half days

    # Days carried over from last year expire on March 31.
    # I assume the days already taken were taken before that.
    carried = person["carried_over"]
    if today > date(today.year, 3, 31):
        carried = min(carried, person["vacation_taken"])

    return max(allowance + carried - person["vacation_taken"], 0)
