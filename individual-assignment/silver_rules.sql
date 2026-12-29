-- These temporary DuckDB functions last for the current connection.
-- The notebook and the unit tests both load this file.

CREATE OR REPLACE TEMP MACRO clean_branch_id(raw_id) AS
    NULLIF(upper(trim(raw_id)), '');

-- Keep unfamiliar age bands visible so a later data check can flag them.
CREATE OR REPLACE TEMP MACRO clean_age_band(raw_band) AS
    CASE lower(trim(raw_band))
        WHEN '<12' THEN 'Under 12'
        WHEN 'under 12' THEN 'Under 12'
        WHEN '60 plus' THEN '60+'
        ELSE NULLIF(regexp_replace(trim(raw_band),
                     '^([0-9]+) *(-|to) *([0-9]+)$', '\1-\3', 'i'), '')
    END;

-- A blank is missing. A non-blank date we cannot read should stop the run.
CREATE OR REPLACE TEMP MACRO library_date(raw_date) AS
    CAST(strptime(NULLIF(trim(raw_date), ''),
                  ['%Y-%m-%d', '%d/%m/%Y', '%d %b %Y']) AS DATE);

-- The next two functions take parsed DATE values.
CREATE OR REPLACE TEMP MACRO invalid_sequence(loaned, due, returned) AS
    due < loaned OR (returned IS NOT NULL AND returned < loaned);

-- NULL means we cannot assess lateness. Zero means a valid, on-time return.
CREATE OR REPLACE TEMP MACRO loan_days_late(loaned, due, returned) AS
    CASE
        WHEN loaned IS NULL OR due IS NULL OR returned IS NULL THEN NULL
        WHEN invalid_sequence(loaned, due, returned) THEN NULL
        WHEN returned <= due THEN 0
        ELSE returned - due
    END;
