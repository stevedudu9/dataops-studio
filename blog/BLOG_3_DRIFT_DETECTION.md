# Detecting Data Drift in Dataset Versions

Data quality is not a one-time problem. A dataset may look clean today but change significantly in the next version. DataOps Studio includes a version comparison and drift detection module to help users monitor these changes.

## What Is Data Drift?

Data drift occurs when the statistical properties of a dataset change over time. For example, customer ages may shift, salary distributions may change, a category may become more common, or a column may disappear from a new dataset version.

Drift matters because dashboards, statistical models, and machine learning systems often assume that future data looks similar to past data.

## Version Comparison

The app compares a baseline dataset with a current dataset and reports:

- Added columns
- Removed columns
- Common columns
- Row count changes
- Column count changes
- Numeric mean differences
- Missing percentage changes

This gives users a quick view of schema and content changes.

## Numeric Drift

For numeric columns, the app uses the Kolmogorov-Smirnov test from SciPy. This test compares two distributions and produces a statistic and p-value. A low p-value suggests that the current distribution may differ from the baseline distribution.

## Categorical Drift

For categorical columns, the app compares category proportions between the baseline and current datasets. It calculates a distance score based on how much the category distribution changed.

## Schema Drift

Schema drift is detected by comparing column names between versions. Added or removed columns can break reports, models, or downstream pipelines, so schema changes are shown separately from value-level drift.

## Why Drift Detection Belongs in DataOps

Drift detection helps teams move from one-time cleaning to continuous monitoring. It gives analysts and engineers a way to catch changes before they affect dashboards, statistical models, or business decisions.

## Outcome

The drift module turns DataOps Studio into a monitoring tool as well as a preparation tool. It helps users understand not only whether a dataset is clean, but whether it remains stable across versions.
