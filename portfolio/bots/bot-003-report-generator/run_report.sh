#!/bin/bash
# Run on REPORTSERVER01 only
# Scheduled: MANUALLY (reminder in Outlook calendar - mwilliams)
# Last run: check C:\Reports\Weekly for date

cd "C:\RPA\bots\report-generator"
python generate_report.py >> "C:\RPA\logs\report_run.log" 2>&1

if [ $? -ne 0 ]; then
    # no automated alerting - email mwilliams manually if this fails
    echo "FAILED at $(date)" >> "C:\RPA\logs\report_run.log"
fi
