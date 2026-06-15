from bmi_config import CM_PER_INCH, IMPERIAL_UNITS, KG_PER_LB


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Convert height to meters and return BMI rounded to 2 decimals."""
    height_m = height_cm / 100.0
    if height_m <= 0:
        raise ValueError("Height must be greater than zero.")
    return round(weight_kg / (height_m * height_m), 2)


def get_category(bmi: float) -> str:
    """Return BMI category based on standard adult ranges."""
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25.0:
        return "Normal"
    if bmi < 30.0:
        return "Overweight"
    return "Obese"


def get_health_tip(category: str) -> str:
    """Return a short, general wellness note for the BMI category."""
    tips = {
        "Underweight": "Consider balanced meals with enough protein and speak with a clinician if weight loss was unplanned.",
        "Normal": "Keep steady habits: regular movement, sleep, hydration, and a balanced diet.",
        "Overweight": "Small, consistent changes in activity and food choices can help move BMI toward the healthy range.",
        "Obese": "A clinician or dietitian can help set safe, realistic goals for long-term progress.",
    }
    return tips.get(category, "Use BMI as a screening tool, not a complete health diagnosis.")


def get_healthy_weight_range(height_cm: float) -> tuple[float, float]:
    """Return the healthy BMI weight range for a height in kilograms."""
    height_m = height_cm / 100.0
    return round(18.5 * height_m * height_m, 1), round(24.9 * height_m * height_m, 1)


def convert_to_metric(weight: float, height: float, unit_system: str) -> tuple[float, float]:
    """Convert input values to kilograms and centimeters."""
    if unit_system == IMPERIAL_UNITS:
        return weight * KG_PER_LB, height * CM_PER_INCH
    return weight, height


def validate_inputs(username: str, weight_str: str, height_str: str, unit_system: str):
    """Validate user input and return either an error message or parsed metric values."""
    if not username or not username.strip():
        return "Username is required.", None, None

    try:
        weight = float(weight_str)
        height = float(height_str)
    except (TypeError, ValueError):
        return "Weight and height must be valid numbers.", None, None

    if unit_system == IMPERIAL_UNITS:
        if not 44 <= weight <= 660:
            return "Weight must be between 44 and 660 lb.", None, None
        if not 39 <= height <= 98:
            return "Height must be between 39 and 98 inches.", None, None
    else:
        if not 20 <= weight <= 300:
            return "Weight must be between 20 and 300 kg.", None, None
        if not 100 <= height <= 250:
            return "Height must be between 100 and 250 cm.", None, None

    weight_kg, height_cm = convert_to_metric(weight, height, unit_system)
    return None, round(weight_kg, 2), round(height_cm, 2)
