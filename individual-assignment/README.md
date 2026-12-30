
# Library borrowing patterns and return performance

This project uses generated library records to explore three questions that are relevant to library managers:

1. How does borrowing vary by month, lending branch and item category?
2. Which branches and member groups have higher late return rates, and how long are the delays?
3. What share of late returns comes from members who returned at least two loans late?

## How the pipeline works

[The notebook](pipeline.ipynb) uses Python and DuckDB to build three layers of the Medallion architecture. 

- **Bronze** loads the four CSVs as text and records the source filename and load time.
- **Silver** standardises identifiers, categories and dates, removes duplicate records and flags data quality issues. Left joins keep one row per loan in  `silver_loans_enriched`, including loans with unmatched members or items.
- **Gold** prepares three CSVs for Tableau. Each file contains a Gold table and answers a different question.

[config.py](config.py) defines the paths and table names. The notebook and the unit tests share the cleaning and date rules in [silver_rules.sql](silver_rules.sql).

## Run the project

Windows PowerShell, Python 3.13 and VS Code with the Python and Jupyter extensions were used. Open the `individual-assignment` folder in VS Code and run the commands from that folder.

1. Create `data/raw/` and place the four original files there. Keep their names as `branches.csv`, `members.csv`, `items.csv` and `loans.csv`. The repository excludes the generated data, which can be generated via [module generator](https://github.com/MJMortensonWarwick/AnalyticsEngineering2026/blob/main/library_data_generator.ipynb). Check that the input files and columns match this pipeline before using another extract.
2. On a fresh setup, create a virtual environment and install the [dependencies](requirements.txt).

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Open `pipeline.ipynb` and select `.venv\Scripts\python.exe` as the notebook kernel. Restart the kernel and choose **Run All**.
4. Review the validation results in sections 8-10. The notebook writes the database to `database/library.duckdb` and the Gold files to `data/exports/`.

The pipeline uses a full refresh approach, replacing existing tables and exports on each run to prevent duplicate accumulation.

### Tableau outputs

Connect the CSVs as separate data sources because each row represents something different, as they each answer different business questions.

- `gold_borrowing_activity.csv`
- `gold_return_performance.csv`
- `gold_member_behaviour.csv`

### Checks

Section 6 runs eight unit tests in an in-memory database. To run [the tests](tests/test_silver.py) separately without the CSVs, use the following command.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_silver.py
```
