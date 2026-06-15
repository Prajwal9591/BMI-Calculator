DB_PATH = "bmi_records.db"

METRIC_UNITS = "Metric (kg, cm)"
IMPERIAL_UNITS = "Imperial (lb, in)"
UNIT_OPTIONS = (METRIC_UNITS, IMPERIAL_UNITS)

KG_PER_LB = 0.45359237
CM_PER_INCH = 2.54

CATEGORY_COLORS = {
    "Underweight": "#fff4cc",
    "Normal": "#d5f4e6",
    "Overweight": "#ffe5b4",
    "Obese": "#f9d6d5",
}

DEFAULT_RESULT_TEXT = "BMI result will appear here."
DEFAULT_STATS_TEXT = "Enter a username to view saved records."
