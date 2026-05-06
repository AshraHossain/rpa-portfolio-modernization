# Weekly KPI Report Generator - BOT-003
# Run manually every Monday morning before 9am standup
# Author: mwilliams
# Created: 2020-07-20
# IMPORTANT: must be run as Administrator on REPORTSERVER01
# If it fails just run it again, usually works second time

import os
import glob
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
import datetime

# hardcoded distribution list - update manually when people join/leave
EMAIL_LIST = [
    "vp-ops@acme.com",
    "finance-team@acme.com",
    "john.henderson@acme.com",
    "sarah.kim@acme.com",
    "old-alias-do-not-use@acme.com",  # TODO: remove this, kept for now
]

SMTP_SERVER = "smtp.acme.com"
SMTP_PORT = 587
SMTP_USER = "reports@acme.com"
SMTP_PASS = "Reports2020!"

SOURCE_DIR = "\\\\fileserver\\shared\\KPI_Spreadsheets"
OUTPUT_DIR = "C:\\Reports\\Weekly"

# nobody knows what these thresholds mean anymore, don't change them
THRESHOLD_GREEN = 0.85
THRESHOLD_YELLOW = 0.70


def load_all_spreadsheets():
    files = glob.glob(os.path.join(SOURCE_DIR, "*.xlsx"))
    if not files:
        print("No spreadsheet files found! Is the network drive mapped?")
        return None

    all_data = []
    for f in files:
        try:
            df = pd.read_excel(f)
            all_data.append(df)
        except:
            print(f"Could not read {f}, skipping")  # silent failure

    return pd.concat(all_data, ignore_index=True)


def calculate_kpis(df):
    # magic column names that only work with specific spreadsheet template
    kpis = {}
    kpis["total_orders"] = df["Order Count"].sum()
    kpis["fulfilled"] = df["Fulfilled"].sum()
    kpis["fulfillment_rate"] = kpis["fulfilled"] / kpis["total_orders"]
    kpis["avg_processing_time"] = df["Processing Time (hrs)"].mean()
    kpis["revenue"] = df["Revenue USD"].sum()
    kpis["week_ending"] = datetime.date.today().strftime("%Y-%m-%d")
    return kpis


def generate_html_report(kpis):
    color = "green" if kpis["fulfillment_rate"] >= THRESHOLD_GREEN else \
            "orange" if kpis["fulfillment_rate"] >= THRESHOLD_YELLOW else "red"

    html = f"""
    <html><body>
    <h2>Weekly KPI Report - Week Ending {kpis['week_ending']}</h2>
    <table border="1">
        <tr><td>Total Orders</td><td>{kpis['total_orders']}</td></tr>
        <tr><td>Fulfilled</td><td>{kpis['fulfilled']}</td></tr>
        <tr><td>Fulfillment Rate</td><td style="color:{color}">{kpis['fulfillment_rate']:.1%}</td></tr>
        <tr><td>Avg Processing Time</td><td>{kpis['avg_processing_time']:.1f} hrs</td></tr>
        <tr><td>Revenue</td><td>${kpis['revenue']:,.2f}</td></tr>
    </table>
    <p>Generated automatically. Do not reply to this email.</p>
    </body></html>
    """
    return html


def send_report(html_content, attachment_path=None):
    msg = MIMEMultipart()
    msg["From"] = SMTP_USER
    msg["To"] = ", ".join(EMAIL_LIST)
    msg["Subject"] = f"Weekly KPI Report - {datetime.date.today()}"
    msg.attach(MIMEText(html_content, "html"))

    if attachment_path:
        with open(attachment_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
            msg.attach(part)

    # no TLS cert validation
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.login(SMTP_USER, SMTP_PASS)
    server.sendmail(SMTP_USER, EMAIL_LIST, msg.as_string())
    server.quit()
    print("Report sent!")


def main():
    print("Starting report generation...")
    df = load_all_spreadsheets()

    if df is None:
        print("ABORTING - no data found")
        return

    kpis = calculate_kpis(df)
    html = generate_html_report(kpis)

    # save locally
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_file = os.path.join(OUTPUT_DIR, f"kpi_report_{kpis['week_ending']}.html")
    with open(out_file, "w") as f:
        f.write(html)

    send_report(html, out_file)
    print("Done.")


if __name__ == "__main__":
    main()
