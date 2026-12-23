# Zippto night delivery analysis
- `sql/01_clean.sql`, `sql/02_questions.sql`: cleaning and the 12 questions (`python run.py`)
- `experiment.py`: experiment readout
- `app.py`: Streamlit dashboard (`streamlit run app.py`)
- `report.pdf`: CFO memo and full report (rebuild: `python build.py`)

Put the dataset CSVs in the repo root to re-run the analysis. Needs duckdb, pandas, scipy, reportlab, pyarrow.
