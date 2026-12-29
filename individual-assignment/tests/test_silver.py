"""Section 6. Small examples for the same DuckDB rules used in Silver."""

from datetime import date
from pathlib import Path

import duckdb
import pytest


@pytest.fixture
def db():
    # Give each test an empty database. No CSV or project database is opened.
    rules = Path(__file__).resolve().parents[1] / "silver_rules.sql"
    with duckdb.connect(":memory:") as connection:
        connection.execute(rules.read_text(encoding="utf-8"))
        yield connection


def test_branch_id(db):
    result = db.execute("""
        SELECT clean_branch_id(' b04 '), clean_branch_id('B04'),
               clean_branch_id('   ')
    """).fetchone()
    assert result == ("B04", "B04", None)


def test_age_band(db):
    result = db.execute("""
        SELECT clean_age_band('18 to 34'), clean_age_band('18 - 34'),
               clean_age_band('60 plus'), clean_age_band('<12'),
               clean_age_band('under 12'), clean_age_band('60+ ')
    """).fetchone()
    assert result == ("18-34", "18-34", "60+", "Under 12", "Under 12", "60+")


def test_three_date_formats(db):
    # The slash date must be 8 March, not 3 August.
    result = db.execute("""
        SELECT library_date('2025-03-08'), library_date('08/03/2025'),
               library_date('08 Mar 2025')
    """).fetchone()
    assert result == (date(2025, 3, 8),) * 3


def test_impossible_date_raises_error(db):
    # An impossible date must not silently become an outstanding loan.
    with pytest.raises((duckdb.ConversionException, duckdb.InvalidInputException)):
        db.execute("SELECT library_date('31/02/2025')").fetchone()


def assess_return(db, returned, due="2025-01-22"):
    # Synthetic loan taken out on 1 January. The ? values come from the test.
    return db.execute("""
        WITH example AS (
            SELECT DATE '2025-01-01' AS loan_date,
                   library_date(?) AS due_date,
                   library_date(?) AS return_date
        )
        SELECT invalid_sequence(loan_date, due_date, return_date) AS invalid_dates,
               loan_days_late(loan_date, due_date, return_date) AS days_late,
               days_late > 0 AS is_late
        FROM example
    """, [due, returned]).fetchone()


# Each expected result is (invalid_dates, days_late, is_late).
# DuckDB returns SQL NULL to Python as None.
def test_early_and_on_due_date(db):
    assert assess_return(db, "2025-01-20") == (False, 0, False)
    assert assess_return(db, "2025-01-22") == (False, 0, False)


def test_three_days_late(db):
    assert assess_return(db, "2025-01-25") == (False, 3, True)


def test_outstanding_loan(db):
    for missing in ("", "   ", None):
        assert assess_return(db, missing) == (False, None, None)


def test_invalid_date_sequences(db):
    assert assess_return(db, "2024-12-31") == (True, None, None)
    assert assess_return(db, "2025-01-03", due="2024-12-31") == (True, None, None)
