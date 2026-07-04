# DataOps Studio - Project Summary

DataOps Studio is an intelligent data engineering and data quality platform designed to automate the preparation of structured datasets before statistical analysis, business intelligence, or machine learning. The application streamlines the data preparation process by integrating data ingestion, quality assessment, cleaning, transformation, validation, profiling, monitoring, and reporting into a single interactive platform.

The project was developed as a fully functional Streamlit web application supporting CSV, Excel, and JSON datasets. It enables users to upload raw datasets, evaluate data quality, identify common data issues, perform automated cleaning and feature transformation, validate business rules, compare dataset versions, detect data drift, and generate professional data quality reports.

## Features Implemented

### Data Ingestion

- Upload CSV, Excel, and JSON datasets
- Dataset preview and metadata inspection
- Basic file validation and empty-upload handling

### Data Quality Assessment

- Data Quality Score from 0 to 100
- Missing value detection
- Duplicate detection
- Constant variable detection
- Invalid or future date detection
- Outlier detection
- High-cardinality variable detection
- Class imbalance detection

### Automated Data Cleaning

- Duplicate removal
- Missing value imputation
- Text trimming and standardization
- Date parsing
- Category standardization
- Optional outlier treatment

### Data Transformation

- Z-score standardization
- Min-max normalization
- One-hot encoding
- Date feature extraction
- Feature engineering for downstream analytics

### Validation Engine

Supports configurable business rules including:

- Required fields
- Unique values
- Age greater than or equal to 0
- Salary greater than 0
- Valid email format
- No future dates

### Data Profiling

- Summary statistics
- Variable distributions
- Missing value visualization
- Correlation heatmaps
- Dataset profiling dashboard

### Dataset Version Comparison

- Schema comparison
- Row and column changes
- Numeric value comparison
- Version comparison summary

### Data Drift Detection

- Numeric distribution drift
- Categorical distribution drift
- Schema drift detection through version comparison

### AI Data Quality Assistant

A rule-based recommendation engine automatically identifies data quality issues and suggests corrective actions to improve dataset reliability.

### Pipeline Builder

Users can configure reusable preprocessing workflows including:

- Cleaning
- Validation
- Transformation
- Export

### Export System

- Cleaned datasets
- Transformed datasets
- Pipeline configuration
- HTML data quality report

## Validation

The application was audited and tested to improve reliability.

Validation included:

- Python syntax verification
- Streamlit compatibility updates
- Robust handling of empty or invalid uploads
- Automated functional audit script
- Successful application rendering
- HTTP 200 response verification

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- SciPy
- Plotly
- OpenPyXL

Scikit-learn is not used in this implementation. Scaling and encoding are implemented directly with Pandas and NumPy, while SciPy supports statistical checks used in the quality and drift workflow.

## Outcome

DataOps Studio demonstrates how data engineering, data quality management, and workflow automation can be integrated into a single platform for preparing reliable, analysis-ready datasets. The project showcases practical skills in data engineering, preprocessing, validation, transformation, dashboard development, and software engineering, making it a strong portfolio project for data analytics, data science, and data engineering roles.
