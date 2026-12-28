"""Build one local day's solar summary from half-hourly energy estimates."""
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from math import fsum, isfinite
from zoneinfo import ZoneInfo

SLOT = timedelta(minutes=30)


@dataclass(frozen=True)
class Estimate:
    start: datetime
    kwh: float


def periods(day: date, zone: ZoneInfo):
    """Iterate in UTC between local midnights, including both repeated hours."""
    start = datetime.combine(day, time.min, zone).astimezone(UTC)
    end = datetime.combine(day + timedelta(days=1), time.min, zone).astimezone(UTC)
    while start < end:
        yield start
        start += SLOT


def summarise(day, zone, estimates):
    expected = list(periods(day, zone))
    slots = {}
    for row in estimates:
        if row.start.utcoffset() is None:
            raise ValueError("A timestamp needs a UTC offset")
        start = row.start.astimezone(UTC)
        if start not in expected:
            raise ValueError("Unexpected date or interval")
        # JSON true and false are flags, even though Python treats bool as an int.
        if isinstance(row.kwh, bool) or not isinstance(row.kwh, (float, int)):
            raise ValueError("Invalid energy estimate")
        if not isfinite(row.kwh) or row.kwh < 0:
            raise ValueError("Invalid energy estimate")
        if start in slots and slots[start] != row.kwh:
            raise ValueError("Conflicting estimates for one interval")
        slots[start] = row.kwh

    if len(slots) != len(expected):
        return f"Forecast incomplete for {day}. Received {len(slots)} of {len(expected)} intervals."
    total = fsum(slots.values())
    text = f"Solar forecast for {day}: {total:.1f} kWh."
    if total == 0:
        return text
    start = max(expected, key=slots.get)
    local = start.astimezone(zone)
    return f"{text} Strongest half-hour starts at {local:%H:%M %Z} ({slots[start]:.2f} kWh)."


if __name__ == "__main__":
    day = date(2025, 6, 1)
    zone = ZoneInfo("Europe/London")
    samples = [Estimate(t, round(max(0, 1 - abs(i - 26) / 12), 3))
               for i, t in enumerate(periods(day, zone))]
    print(summarise(day, zone, samples))
    print(summarise(day, zone, samples[:-1]))
