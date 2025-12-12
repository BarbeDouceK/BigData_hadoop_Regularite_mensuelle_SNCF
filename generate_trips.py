import csv
import random
from pathlib import Path

# Minimal, self-contained generator for trips.csv with realistic French station names
# around the Nantes area. Adjust the constants below if you want more/less data.

OUTPUT_FILE = Path("trips.csv")
ROUTE_COUNT = 300  # number of distinct route_ids to create
TRIPS_PER_ROUTE = 2  # one outbound + one return
RANDOM_SEED = 42  # make runs reproducible; change or remove for fresh mixes

# Stations within or around the Nantes region
STATIONS = [
    "Nantes",
    "Rezé-Pont-Rousseau",
    "Bouaye",
    "Sainte-Pazanne",
    "Pornic",
    "Saint-Gilles-Croix-de-Vie",
    "Saint-Hilaire-de-Riez",
    "Challans",
    "La Roche-sur-Yon",
    "Clisson",
    "Cholet",
    "Ancenis",
    "Ancenis-Saint-Géréon",
    "Savenay",
    "La Baule-Escoublac",
    "La Baule-les-Pins",
    "Le Pouliguen",
    "Le Croisic",
    "Saint-Nazaire",
    "Montoir-de-Bretagne",
    "Donges",
    "Redon",
    "Vannes",
    "Auray",
    "Rennes",
    "Angers Saint-Laud",
    "Nort-sur-Erdre",
    "Châteaubriant",
    "Vertou",
    "Couëron",
    "Orvault",
    "Carquefou",
    "Blain",
    "Herbignac",
    "Guérande",
    "Les Sables-d'Olonne",
    "Bressuire",
    "La Rochelle",
]


def pick_station_pair() -> tuple[str, str]:
    """Return two distinct stations."""
    dep, arr = random.sample(STATIONS, 2)
    return dep, arr


def generate_trips():
    random.seed(RANDOM_SEED)
    rows = []

    for idx in range(1, ROUTE_COUNT + 1):
        route_id = f"R{idx:03d}"
        dep, arr = pick_station_pair()

        # Outbound
        rows.append(
            {
                "trip_id": f"TR{idx:03d}A",
                "route_id": route_id,
                "trip_name": f"{dep} - {arr}",
            }
        )
        # Return (swap)
        rows.append(
            {
                "trip_id": f"TR{idx:03d}B",
                "route_id": route_id,
                "trip_name": f"{arr} - {dep}",
            }
        )

    return rows


def write_csv(rows):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["trip_id", "route_id", "trip_name"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    data = generate_trips()
    write_csv(data)
    print(f"Wrote {len(data)} trips to {OUTPUT_FILE.resolve()}")

