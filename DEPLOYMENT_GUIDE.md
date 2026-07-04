# DataOps Studio - Deployment Guide

This guide explains how to deploy DataOps Studio as a public portfolio app.

## Recommended Option: Streamlit Community Cloud

1. Create a GitHub repository named `dataops-studio`.
2. Upload these project files to the repository root:
   - `app.py`
   - `requirements.txt`
   - `.streamlit/config.toml`
   - `sample_data/customer_quality_sample.csv`
   - `README.md`
   - `PROJECT_SUMMARY.md`
3. Go to Streamlit Community Cloud and create a new app.
4. Select the GitHub repository.
5. Set the main file path to `app.py`.
6. Deploy the app.
7. Open the public app URL and test the sample dataset, upload flow, quality score, cleaning, validation, drift, and exports.

## Alternative Option: Render

This folder includes `render.yaml` and `Procfile`.

1. Push the project to GitHub.
2. Create a new Render web service from the repository.
3. Use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
4. Deploy and verify the live URL.

## Local Smoke Test Before Deployment

Run:

```powershell
& "C:\Users\steve\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m streamlit run app.py
```

Then verify:

- The app loads without errors.
- The sample dataset appears.
- The quality score renders.
- Cleaning and transformation outputs can be downloaded.
- Validation rules show failed records.
- Version comparison and drift sections render.
- HTML report export works.

## Deployment Notes

- No database or API credentials are required for this version.
- The app is stateless: uploaded files are processed during the session and are not persisted.
- Scikit-learn is not required.
- Excel support depends on `openpyxl`.
- If the app is deployed behind a platform proxy, use the platform-provided URL rather than hard-coded localhost links.
