# Netflix Data Engineering

This repository contains a Netflix dataset and a desktop dashboard script to explore it.

## Files

- `netflix.csv` - Netflix dataset used by the dashboard.
- `desktop_dashboard.py` - Tkinter desktop app for exploring Netflix content counts and trends.
- `requirements.txt` - Python package dependencies.
- `NF analysis.ipynb` - Jupyter notebook analysis file.

## Setup

Install the dependencies in the repository Python environment:

```bash
python -m pip install -r requirements.txt
```

## Run the desktop dashboard

From the repository root:

```bash
python desktop_dashboard.py
```

If your dataset file is named `netflix_content.csv` instead of `netflix.csv`, run:

```bash
python desktop_dashboard.py netflix_content.csv
```

## Notes

The app uses a simple Pandas DataFrame and Matplotlib charts inside Tkinter. It can display:

- Titles by content type
- Top countries/regions
- Titles by release year
- Duration histogram
