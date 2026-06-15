from datetime import datetime


def format_record_date(value: str) -> str:
    """Format an ISO date for display."""
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return value
