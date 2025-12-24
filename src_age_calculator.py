#!/usr/bin/env python3
"""
Age calculator library + CLI.

Functions:
- calculate_age(birth_date, on_date) -> AgeResult(years, months, days)
- AgeResult.format(fmt=None) -> str

CLI usage (see README.md)
"""
from dataclasses import dataclass
from datetime import date, datetime
import argparse
import json
import calendar
from typing import Tuple, Optional


@dataclass(frozen=True)
class AgeResult:
    years: int
    months: int
    days: int

    def as_dict(self) -> dict:
        return {"years": self.years, "months": self.months, "days": self.days}

    def format(self, fmt: Optional[str] = None) -> str:
        """
        Format the age. Default is "X years, Y months, Z days".
        You may pass fmt like "{years}y {months}m {days}d" or any other template
        using the keys: years, months, days.
        """
        if fmt:
            return fmt.format(**self.as_dict())
        parts = []
        if self.years == 1:
            parts.append(f"{self.years} year")
        else:
            parts.append(f"{self.years} years")
        if self.months == 1:
            parts.append(f"{self.months} month")
        else:
            parts.append(f"{self.months} months")
        if self.days == 1:
            parts.append(f"{self.days} day")
        else:
            parts.append(f"{self.days} days")
        return ", ".join(parts)


def _ensure_date(obj) -> date:
    if isinstance(obj, date):
        return obj
    if isinstance(obj, datetime):
        return obj.date()
    if isinstance(obj, str):
        return datetime.strptime(obj, "%Y-%m-%d").date()
    raise TypeError("date must be a datetime.date, datetime.datetime, or YYYY-MM-DD string")


def calculate_age(birth_date, on_date: Optional[date] = None) -> AgeResult:
    """
    Calculates age difference between birth_date and on_date.
    birth_date and on_date can be date/datetime objects or 'YYYY-MM-DD' strings.
    Returns AgeResult(years, months, days).
    """
    b = _ensure_date(birth_date)
    if on_date is None:
        on = date.today()
    else:
        on = _ensure_date(on_date)

    if on < b:
        raise ValueError("on_date must be the same as or after birth_date")

    # Start with year difference
    years = on.year - b.year
    months = on.month - b.month
    days = on.day - b.day

    # If days negative, borrow from previous month
    if days < 0:
        # get the previous month relative to `on`
        prev_month = on.month - 1 or 12
        prev_year = on.year if on.month != 1 else on.year - 1
        _, days_in_prev_month = calendar.monthrange(prev_year, prev_month)
        days += days_in_prev_month
        months -= 1

    # If months negative, borrow from years
    if months < 0:
        months += 12
        years -= 1

    return AgeResult(years=years, months=months, days=days)


def _parse_args(argv=None):
    p = argparse.ArgumentParser(description="Calculate age in years, months and days.")
    p.add_argument("birthdate", help="Birth date in YYYY-MM-DD format")
    p.add_argument("--on-date", "-o", help="Compare to this date (YYYY-MM-DD). Default: today")
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.add_argument("--format", "-f", help="Output format string with {years}, {months}, {days}")
    return p.parse_args(argv)


def _main(argv=None):
    args = _parse_args(argv)
    try:
        res = calculate_age(args.birthdate, args.on_date)
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(2)

    if args.json:
        print(json.dumps(res.as_dict()))
    else:
        out = res.format(args.format)
        print(out)


if __name__ == "__main__":
    _main()