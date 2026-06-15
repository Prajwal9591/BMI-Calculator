# BMI Calculator

A desktop BMI Calculator built with Python, Tkinter, SQLite, and Matplotlib. The app calculates BMI, stores user history, displays BMI trends, and supports exporting saved records to CSV.

## Features

- Calculate BMI using metric units or imperial units
- Automatically convert imperial input to metric before saving
- Show BMI category and a healthy weight range
- Save each result to a local SQLite database
- View saved BMI history by username
- Plot BMI trend graphs over time
- Export user history to CSV
- Delete selected history records

## Project Structure

```text
BMI Calculator/
├── bmi_db.py          # App entry point
├── bmi_config.py      # Constants and app settings
├── bmi_database.py    # SQLite database functions
├── bmi_logic.py       # BMI calculation, validation, and health logic
├── bmi_ui.py          # Tkinter user interface
├── bmi_utils.py       # Shared formatting helpers
├── bmi_records.db     # Local SQLite database
└── README.md
```

## Requirements

- Python 3.10 or newer
- Matplotlib

Tkinter and SQLite are included with most standard Python installations.

## Installation

Install Matplotlib if it is not already available:

```powershell
pip install matplotlib
```

## Run The App

From the project folder, run:

```powershell
python bmi_db.py
```

## How To Use

1. Enter a username.
2. Choose metric or imperial units.
3. Enter weight and height.
4. Click `Calculate` to save and display the BMI result.
5. Click `View Trends` to show the user’s BMI graph.
6. Use `Refresh History`, `Export CSV`, or `Delete Selected` to manage saved records.

## Data Storage

BMI records are stored locally in `bmi_records.db`. The app saves weight and height in metric units, even when the input is entered using imperial units.

## Notes

BMI is a general screening tool and does not replace medical advice. For personal health decisions, consult a qualified healthcare professional.
