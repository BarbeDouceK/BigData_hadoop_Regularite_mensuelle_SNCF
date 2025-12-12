import csv
import random
from pathlib import Path
from typing import List, Dict

# Ajoute ~5% d'enregistrements corrompus au fichier trips.csv
# Entrée : data/trips.csv (ou trips.csv à la racine si non trouvé)
# Sortie : data/tripss_malforemed_records.csv (nom demandé)

DATA_DIR = Path("data")
PRIMARY_INPUT = DATA_DIR / "trips.csv"
FALLBACK_INPUT = Path("trips.csv")
OUTPUT = DATA_DIR / "trips_malformed_records.csv"  # conserve l'orthographe demandée

MALFORMED_RATE = 0.05
RANDOM_SEED = 123


def resolve_input() -> Path:
    if PRIMARY_INPUT.exists():
        return PRIMARY_INPUT
    return FALLBACK_INPUT


def read_csv(path: Path) -> tuple[List[Dict[str, str]], List[str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = [h for h in (reader.fieldnames or []) if h is not None]
        rows: List[Dict[str, str]] = []
        for row in reader:
            cleaned = {k: v for k, v in row.items() if k in headers}
            rows.append(cleaned)
        return rows, headers


def write_csv(path: Path, rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        sanitized = [{k: row.get(k, "") for k in fieldnames} for row in rows]
        writer.writerows(sanitized)


def corrupt_row(row: Dict[str, str], headers: List[str]) -> Dict[str, str]:
    corrupted = dict(row)
    if not headers:
        return corrupted
    target_fields = random.sample(headers, k=min(2, len(headers)))
    for field in target_fields:
        strategy = random.choice(["empty", "garbage", "bad_time", "bad_date"])
        if strategy == "empty":
            corrupted[field] = ""
        elif strategy == "garbage":
            corrupted[field] = "MALFORMED"
        elif strategy == "bad_time":
            corrupted[field] = "99:99:99"
        elif strategy == "bad_date":
            corrupted[field] = "2025-13-40"
    return corrupted


def add_malformed_rows(rows: List[Dict[str, str]], headers: List[str]) -> List[Dict[str, str]]:
    if not rows:
        return rows
    count = max(1, int(round(len(rows) * MALFORMED_RATE)))
    sampled = random.sample(rows, k=count)
    corrupted = [corrupt_row(r, headers) for r in sampled]
    return rows + corrupted


def main():
    random.seed(RANDOM_SEED)
    src = resolve_input()
    if not src.exists():
        raise FileNotFoundError(f"Fichier introuvable: {src}")
    rows, headers = read_csv(src)
    augmented = add_malformed_rows(rows, headers)
    write_csv(OUTPUT, augmented, headers)
    print(
        f"{OUTPUT.name}: {len(rows)} lignes + {len(augmented)-len(rows)} corrompues -> {len(augmented)} total"
    )


if __name__ == "__main__":
    main()

