"""Settings for the community library pipeline."""

from pathlib import Path

# Locate the project using this file, wherever the project is saved.
PROJECT_DIR = Path(__file__).resolve().parent

# Source files, Tableau exports and the local DuckDB database.
RAW_DIR = PROJECT_DIR / "data" / "raw"
EXPORT_DIR = PROJECT_DIR / "data" / "exports"
DATABASE_PATH = PROJECT_DIR / "database" / "library.duckdb"

# Map each dataset name to its input CSV.
RAW_FILES = {
    "branches": RAW_DIR / "branches.csv",
    "members": RAW_DIR / "members.csv",
    "items": RAW_DIR / "items.csv",
    "loans": RAW_DIR / "loans.csv",
}

# Give each dataset a matching Bronze table.
BRONZE_TABLES = {name: f"bronze_{name}" for name in RAW_FILES}

# Silver table names
SILVER_TABLES = {name: f"silver_{name}" for name in RAW_FILES}

# Enriched Silver table
ENRICHED_TABLE = "silver_loans_enriched"

# Gold table names
GOLD_TABLES = {
    "borrowing_activity": "gold_borrowing_activity",
    "return_performance": "gold_return_performance",
    "member_behaviour": "gold_member_behaviour"
}
