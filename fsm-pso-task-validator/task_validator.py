
import csv
import argparse
from pathlib import Path
from collections import Counter

REQUIRED_COLUMNS = [
    "task_id",
    "site_id",
    "resource_id",
    "status"
]

VALID_STATUSES = {
    "Assigned",
    "Dispatched",
    "In Progress",
    "Completed",
    "Cancelled"
}


def validate_tasks(file_path, report_path):
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}"
        )

    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV header is missing.")

        missing_columns = (
            set(REQUIRED_COLUMNS) - set(reader.fieldnames)
        )

        if missing_columns:
            raise ValueError(
                f"Missing columns: {sorted(missing_columns)}"
            )

        tasks = list(reader)

    task_counts = Counter(
        row.get("task_id", "").strip()
        for row in tasks
        if row.get("task_id", "").strip()
    )

    issues = []

    for row_number, task in enumerate(tasks, start=2):
        task_id = task.get("task_id", "").strip()

        for column in REQUIRED_COLUMNS:
            if not task.get(column, "").strip():
                issues.append({
                    "row": row_number,
                    "task_id": task_id or "N/A",
                    "issue": f"Missing {column}"
                })

        if task_id and task_counts[task_id] > 1:
            issues.append({
                "row": row_number,
                "task_id": task_id,
                "issue": "Duplicate task ID"
            })

        status = task.get("status", "").strip()

        if status and status not in VALID_STATUSES:
            issues.append({
                "row": row_number,
                "task_id": task_id or "N/A",
                "issue": f"Invalid status: {status}"
            })

    report = Path(report_path)
    report.parent.mkdir(parents=True, exist_ok=True)

    with report.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["row", "task_id", "issue"]
        )

        writer.writeheader()
        writer.writerows(issues)

    print("\nFSM-PSO Task Validation Report")
    print("-" * 40)
    print(f"Total records : {len(tasks)}")
    print(f"Total issues  : {len(issues)}")
    print(f"Report saved  : {report.resolve()}")

    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="FSM-PSO Task Data Validator"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument(
        "--report",
        default="reports/validation_report.csv"
    )

    args = parser.parse_args()

    try:
        validate_tasks(args.input, args.report)
    except (FileNotFoundError, ValueError, OSError) as error:
        parser.error(str(error))
