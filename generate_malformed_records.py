import csv
import random
from pathlib import Path
from typing import List, Dict

# Ajoute ~5% d'enregistrements "corrompus" (valeurs manquantes ou invalides)
# à deux fichiers :
# - data/real_time_updates.csv -> data/real_time_updates_with_malformed_records.csv
# - data/regularite-mensuelle-ter.csv -> data/regularite-mensuelle-ter_with_malformed_records.csv
#
# Le script est déterministe grâce au RANDOM_SEED. Ajustez MALFORMED_RATE pour
# changer la proportion de lignes corrompues.

DATA_DIR = Path("data")
RT_INPUT = DATA_DIR / "real_time_updates.csv"
RT_OUTPUT = DATA_DIR / "real_time_updates_with_malformed_records.csv"

REG_INPUT = DATA_DIR / "regularite-mensuelle-ter.csv"
REG_OUTPUT = DATA_DIR / "regularite-mensuelle-ter_with_malformed_records.csv"

MALFORMED_RATE = 0.05  # 5%
RANDOM_SEED = 123


def read_csv(path: Path) -> tuple[List[Dict[str, str]], List[str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        # Clean headers to avoid None (can happen with trailing commas)
        headers = [h for h in (reader.fieldnames or []) if h is not None]
        rows = []
        for row in reader:
            # Drop keys not in headers (e.g., None) to prevent csv errors
            cleaned = {k: v for k, v in row.items() if k in headers}
            rows.append(cleaned)
        return rows, headers


def write_csv(path: Path, rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        # Ensure we only write known fields to avoid ValueError
        sanitized = [{k: row.get(k, "") for k in fieldnames} for row in rows]
        writer.writerows(sanitized)


def corrupt_row(row: Dict[str, str], headers: List[str]) -> Dict[str, str]:
    """Return a shallow copy with one or two fields corrupted."""
    corrupted = dict(row)
    if not headers:
        return corrupted

    # Always corrupt at least one field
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


def process_file(input_path: Path, output_path: Path) -> None:
    rows, headers = read_csv(input_path)
    augmented = add_malformed_rows(rows, headers)
    write_csv(output_path, augmented, headers)
    print(f"{output_path.name}: {len(rows)} lignes + {len(augmented)-len(rows)} corrompues -> {len(augmented)} total")


def main():
    random.seed(RANDOM_SEED)
    for src, dest in [
        (RT_INPUT, RT_OUTPUT),
        (REG_INPUT, REG_OUTPUT),
    ]:
        if not src.exists():
            raise FileNotFoundError(f"Fichier introuvable: {src}")
        process_file(src, dest)


if __name__ == "__main__":
    main()

