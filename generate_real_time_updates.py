import csv
import random
from datetime import date, datetime, timedelta, time
from pathlib import Path

# Generates a real_time_updates.csv aligned with the trip_ids from trips.csv.
# Uses the same station list defined in generate_trips.py (imports STATIONS).

from generate_trips import STATIONS  # reuse the exact station names

RANDOM_SEED = 99
DEFAULT_TRIPS_FILE = Path("data/trips.csv")
FALLBACK_TRIPS_FILE = Path("trips.csv")
OUTPUT_FILE = Path("data/real_time_updates.csv")


def resolve_trips_file() -> Path:
    """Pick the most likely trips.csv location."""
    if DEFAULT_TRIPS_FILE.exists():
        return DEFAULT_TRIPS_FILE
    return FALLBACK_TRIPS_FILE


def load_trip_ids(trips_file: Path) -> list[str]:
    """Read trip_id values from trips.csv."""
    with trips_file.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [row["trip_id"] for row in reader if row.get("trip_id")]


def make_times() -> tuple[str, str]:
    """Return scheduled_time and actual_time strings with ~30% heavy delays."""
    # Schedule between 05:00 and 22:59
    hour = random.randint(5, 22)
    minute = random.randint(0, 59)
    base = datetime.combine(date.today(), time(hour=hour, minute=minute))

    if random.random() < 0.30:
        # 30% of cases: big delay between +20 and +25 minutes
        delta_minutes = random.randint(20, 25)
    else:
        # Normal variation: early/late by a few minutes
        delta_minutes = random.randint(-3, 12)

    actual_dt = base + timedelta(minutes=delta_minutes)
    return base.strftime("%H:%M:%S"), actual_dt.strftime("%H:%M:%S")


def generate_updates(trip_ids: list[str]) -> list[dict]:
    """Create one real-time update per trip."""
    random.seed(RANDOM_SEED)
    today = date.today().strftime("%Y-%m-%d")
    rows = []
    for trip_id in trip_ids:
        stop_id = random.choice(STATIONS)
        scheduled_time, actual_time = make_times()
        rows.append(
            {
                "trip_id": trip_id,
                "stop_id": stop_id,
                "scheduled_time": scheduled_time,
                "actual_time": actual_time,
                "date": today,
            }
        )
    return rows


def write_csv(rows: list[dict]):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "trip_id",
                "stop_id",
                "scheduled_time",
                "actual_time",
                "date",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    trips_file = resolve_trips_file()
    if not trips_file.exists():
        raise FileNotFoundError(
            f"trips.csv introuvable: attendu {DEFAULT_TRIPS_FILE} ou {FALLBACK_TRIPS_FILE}"
        )
    trip_ids = load_trip_ids(trips_file)
    updates = generate_updates(trip_ids)
    write_csv(updates)
    print(f"Wrote {len(updates)} updates to {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()

