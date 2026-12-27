
import csv
import argparse
from pathlib import Path
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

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


def clean(value):
    return str(value or "").strip()


def validate_tasks(file_path):
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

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

        tasks = []

        for row_number, row in enumerate(reader, start=2):
            if not any(clean(v) for v in row.values()):
                continue

            tasks.append({
                "row": row_number,
                **{
                    column: clean(row.get(column))
                    for column in REQUIRED_COLUMNS
                }
            })

    task_counts = Counter(
        task["task_id"]
        for task in tasks
        if task["task_id"]
    )

    issues = []
    affected_rows = set()
    severity_counts = Counter()

    for task in tasks:
        row_number = task["row"]
        task_id = task["task_id"]

        for column in REQUIRED_COLUMNS:
            if not task[column]:
                severity = "High"
                issue = f"Missing {column}"

                issues.append({
                    "row": row_number,
                    "task_id": task_id or "N/A",
                    "severity": severity,
                    "issue": issue
                })

        if task_id and task_counts[task_id] > 1:
            issues.append({
                "row": row_number,
                "task_id": task_id,
                "severity": "Critical",
                "issue": "Duplicate task ID"
            })

        status = task["status"]

        if status and status not in VALID_STATUSES:
            issues.append({
                "row": row_number,
                "task_id": task_id or "N/A",
                "severity": "Warning",
                "issue": f"Invalid status: {status}"
            })

    for issue in issues:
        affected_rows.add(issue["row"])
        severity_counts[issue["severity"]] += 1

    total_records = len(tasks)
    affected_records = len(affected_rows)
    valid_records = total_records - affected_records

    return {
        "tasks": tasks,
        "issues": issues,
        "total": total_records,
        "valid": valid_records,
        "affected": affected_records,
        "severity": severity_counts
    }


def export_csv(issues, report_path):
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    columns = ["row", "task_id", "severity", "issue"]

    with path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=columns
        )
        writer.writeheader()
        writer.writerows(issues)


def export_excel(result, report_path):
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()

    # Summary worksheet
    summary = workbook.active
    summary.title = "Summary"

    summary.append(["FSM-PSO Task Validation Report"])
    summary.append(["Metric", "Value"])
    summary.append(["Total Records", result["total"]])
    summary.append(["Valid Records", result["valid"]])
    summary.append(["Records With Issues", result["affected"]])
    summary.append(["Total Issues", len(result["issues"])])
    summary.append(["Critical Issues", result["severity"]["Critical"]])
    summary.append(["High Issues", result["severity"]["High"]])
    summary.append(["Warning Issues", result["severity"]["Warning"]])

    # Issues worksheet
    sheet = workbook.create_sheet("Issues")

    headers = ["Row", "Task ID", "Severity", "Issue"]
    sheet.append(headers)

    for issue in result["issues"]:
        sheet.append([
            issue["row"],
            issue["task_id"],
            issue["severity"],
            issue["issue"]
        ])

    # Formatting
    header_fill = PatternFill(
        "solid", fgColor="1F4E78"
    )

    header_font = Font(
        bold=True, color="FFFFFF"
    )

    for ws in [summary, sheet]:
        ws.freeze_panes = "A2"
        ws.sheet_view.showGridLines = False

        for cell in ws[2] if ws == summary else ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center"
            )

    summary.merge_cells("A1:B1")
    summary["A1"].font = Font(
        bold=True, size=16, color="FFFFFF"
    )
    summary["A1"].fill = header_fill
    summary["A1"].alignment = Alignment(
        horizontal="center"
    )

    summary.column_dimensions["A"].width = 26
    summary.column_dimensions["B"].width = 20

    for row in sheet.iter_rows(min_row=2):
        severity = row[2].value

        if severity == "Critical":
            fill = PatternFill("solid", fgColor="F4CCCC")
        elif severity == "High":
            fill = PatternFill("solid", fgColor="FCE4D6")
        else:
            fill = PatternFill("solid", fgColor="FFF2CC")

        for cell in row:
            cell.fill = fill

    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or ""))
            for cell in column
        )
        letter = get_column_letter(column[0].column)
        sheet.column_dimensions[letter].width = min(
            max(max_length + 4, 12), 45
        )

    sheet.auto_filter.ref = sheet.dimensions

    workbook.save(path)


def main():
    parser = argparse.ArgumentParser(
        description="FSM-PSO Task Data Validator"
    )

    parser.add_argument("--input", required=True)

    parser.add_argument(
        "--report",
        default="reports/validation_report.csv"
    )

    parser.add_argument(
        "--excel-report",
        default="reports/validation_report.xlsx"
    )

    args = parser.parse_args()

    try:
        result = validate_tasks(args.input)

        export_csv(result["issues"], args.report)

        export_excel(result, args.excel_report)

        print("\nFSM-PSO Task Validation Report")
        print("=" * 40)
        print(f"Total records       : {result['total']}")
        print(f"Valid records       : {result['valid']}")
        print(f"Records with issues : {result['affected']}")
        print(f"Total issues        : {len(result['issues'])}")
        print(f"Critical issues     : {result['severity']['Critical']}")
        print(f"High issues         : {result['severity']['High']}")
        print(f"Warning issues      : {result['severity']['Warning']}")

        print("\nReports generated successfully!")
        print(f"CSV   : {Path(args.report).resolve()}")
        print(f"Excel : {Path(args.excel_report).resolve()}")

    except (FileNotFoundError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
