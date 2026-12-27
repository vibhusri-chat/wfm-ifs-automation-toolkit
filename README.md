# wfm-ifs-automation-toolkit
WFM-IFS automation, FSM/PSO operations, SQL diagnostics, Python utilities and PowerShell scripts.


# FSM-PSO Task Data Validator

## Overview
A Python-based utility designed to validate
FSM/PSO task data and identify common data
quality issues in operational workflows.

## Key Features
- Missing field detection
- Duplicate task ID identification
- Task status validation
- CSV-based input processing
- Operational validation reporting

## Technology Stack
- Python 3
- CSV
- Command-line interface

## Use Cases
- FSM/PSO task data validation
- Operational data quality checks
- Integration troubleshooting support
- Automation of repetitive validation activities

## Execution

python task_validator.py --input sample-data/tasks.csv

## Sample Output
The utility identifies:
- Missing resource IDs
- Duplicate task IDs
- Missing site IDs
- Invalid task statuses

## Disclaimer
This is an independent educational project.
It is not an official IFS product or integration.
All sample data is synthetic.
