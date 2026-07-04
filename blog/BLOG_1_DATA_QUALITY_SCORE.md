# Building a Data Quality Score for Structured Datasets

Data quality problems often appear before any statistical model or dashboard is built. Missing values, duplicate records, invalid dates, constant variables, outliers, and imbalanced classes can all distort analysis. In DataOps Studio, I implemented a data quality score to summarize these risks in a single number from 0 to 100.

## Why a Score Helps

A single score does not replace detailed profiling, but it gives users a fast way to understand whether a dataset is ready for analysis. It is especially useful at the beginning of a data pipeline, where analysts need to decide whether to clean, reject, or investigate a dataset.

## Inputs to the Score

The score considers several common data quality dimensions:

- Missing values
- Duplicate records
- Duplicate columns
- Constant variables
- High-cardinality categorical variables
- Mixed data types
- Invalid or future dates
- Numeric outliers
- Class imbalance

Each issue contributes a penalty. The final score starts at 100 and subtracts weighted penalties, capped by category so one issue type does not dominate the entire result.

## Missing Values

Missing values are measured as a percentage of total cells. High missingness reduces confidence because it can bias descriptive statistics, reduce model quality, and hide business process problems.

## Duplicates

Duplicate records are counted using exact row matching. Duplicates are risky because they can overrepresent customers, transactions, or events in downstream analysis.

## Date Issues

The app detects date-like columns and parses them using Pandas. Invalid dates and future dates are flagged because they often indicate formatting errors, system problems, or impossible business events.

## Outliers

For numeric columns, the app uses statistical checks to detect extreme values. Outliers are not automatically considered wrong, but they deserve review before modeling or reporting.

## Why the Method Is Explainable

The scoring method is intentionally transparent. Instead of using a black-box model, each penalty maps to a visible data quality issue. This makes the score easier to explain to business stakeholders and easier to debug.

## Outcome

The quality score gives users an immediate signal about dataset readiness while preserving detailed issue-level diagnostics. This makes it useful for data analysts, data engineers, and data scientists who need reproducible preprocessing workflows.
