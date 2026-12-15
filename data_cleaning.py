"""Root facade delegating data cleaning to src/clean_data.py (single source of truth)."""

from pathlib import Path
from src.clean_data import clean_all_data, RAW_DIR, CLEAN_DIR


def main() -> None:
    stats = clean_all_data(RAW_DIR, CLEAN_DIR)
    print(f"Cleaning complete via src/clean_data.py: {stats}")


if __name__ == "__main__":
    main()
