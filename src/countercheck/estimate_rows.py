"""Select the estimator rows shared by the dashboard and reports."""


def display_estimates(record: dict) -> list[dict]:
    """Skip unsupported replay in presentation views. Keep raw exports complete."""
    return [
        row
        for row in record["estimates"]
        if row["method"] != "replay" or row["status"] != "unavailable"
    ]
