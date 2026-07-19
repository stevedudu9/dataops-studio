# DataOps Studio

DataOps Studio is an interactive Streamlit application for preparing structured datasets before analytics or machine learning. It provides data ingestion, quality scoring, automated cleaning, transformation, validation rules, profiling, dataset comparison, drift detection, recommendations, and exportable reports.

## Live Demo

Try the deployed application: [DataOps Studio on Streamlit Community Cloud](https://stevedudu9-dataops-studio-app-5uhbxe.streamlit.app/)

## Quick Start

From this folder, run:

```powershell
& "C:\Users\steve\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m streamlit run app.py
```

Then open the local URL Streamlit prints in the terminal.

## What It Includes

- CSV, Excel, and JSON upload
- Dataset preview and file metadata
- Data quality score from missingness, duplicates, type issues, constants, cardinality, outliers, and imbalance
- Automated cleaning with logs
- Transformations including scaling, normalization, date features, and encoding
- Business validation rule engine
- Profiling charts and statistics
- Dataset version comparison and schema comparison
- Drift detection for numeric and categorical columns
- AI-style data quality recommendations
- Simple pipeline builder and report export

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- SciPy
- Plotly
- OpenPyXL

Scaling and encoding are implemented with Pandas and NumPy. Scikit-learn is not required for this version.

## Sample Data

Use `sample_data/customer_quality_sample.csv` to exercise missing values, duplicates, invalid email, impossible age/salary, future dates, and class imbalance.
