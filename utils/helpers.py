"""Small presentation helpers."""


def display_value(value) -> str:
    if value is None or str(value).strip() == "":
        return "Unknown"
    return str(value).strip()
