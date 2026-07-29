# DataOps Studio

[![Live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://stevedudu9-dataops-studio-app-5uhbxe.streamlit.app/) [![Repository](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/stevedudu9/dataops-studio) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

DataOps Studio is an interactive data-engineering and data-quality portfolio project. It brings data profiling, quality checks, and operational analytics into one accessible workflow.

## Screenshots

![DataOps Studio workflow](demo/demo_storyboard.gif)

## Features

- Data profiling and quality assessment
- Data-engineering workflow exploration
- Sample-data driven demonstrations
- Interactive Streamlit reporting views

## Technology stack

Python, Streamlit, pandas, data-quality tooling, and YAML-based deployment configuration.

## Installation

```bash
git clone https://github.com/stevedudu9/dataops-studio.git
cd dataops-studio
python -m pip install -r requirements.txt
```

## Running locally

```bash
streamlit run app.py
```

## Project structure

```text
app.py            Streamlit application
sample_data/      Demonstration datasets
demo/             Demonstration media
.streamlit/       Streamlit configuration
requirements.txt  Python dependencies
```

## Methodology

The project profiles input data, surfaces quality signals, and presents operational findings in an interactive workflow. It is designed to demonstrate practical DataOps thinking rather than replace a production data platform.

## Validation and testing

Use the included sample data to validate the expected quality signals and application flow after dependency changes.

## Limitations

The project uses demonstration data and local/cloud-app configuration; production integrations, governance controls, and service-level monitoring are outside its scope.

## Future improvements

- Add repeatable automated checks for sample-data transformations.
- Document production connector contracts separately from the demo.

## License

Distributed under the [MIT License](LICENSE).

---

Built by [Steve Dudu](https://github.com/stevedudu9) · [Portfolio](https://github.com/stevedudu9/data-portfolio)
