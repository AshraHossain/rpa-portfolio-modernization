# GL Data Reconciliation Bot - BOT-004
# Reconciles General Ledger entries between ERP export and bank statement CSV
# Runs nightly at 2am via Task Scheduler on FINSERVER02
# Author: rchen
# Created: 2022-04-10
# Modified: 2023-09-01 - added tolerance threshold after CFO complaint

import pandas as pd
import os
import datetime
import smtplib
from email.mime.text import MIMEText

ERP_EXPORT_DIR = "\\\\finserver02\\erp-exports"
BANK_EXPORT_DIR = "\\\\finserver02\\bank-exports"
RECONCILED_OUTPUT = "\\\\finserver02\\reconciliation-results"

# reconciliation tolerance - amounts within this are considered matched
# changed from 0.01 to 0.05 on 2023-09-01 per CFO approval (email thread: RE: recon failures)
MATCH_TOLERANCE = 0.05

NOTIFY_EMAIL = "finance-alerts@acme.com"
SMTP_SERVER = "smtp.acme.com"

# columns expected in ERP export - if template changes this breaks
ERP_COLUMNS = ["transaction_id", "gl_account", "debit", "credit", "posting_date", "reference", "description"]
BANK_COLUMNS = ["date", "description", "debit", "credit", "balance", "reference_no"]


def load_latest_file(directory, prefix):
    files = [f for f in os.listdir(directory) if f.startswith(prefix) and f.endswith(".csv")]
    if not files:
        raise FileNotFoundError(f"No files with prefix '{prefix}' found in {directory}")
    files.sort(reverse=True)
    return os.path.join(directory, files[0])


def load_erp_data():
    path = load_latest_file(ERP_EXPORT_DIR, "gl_export_")
    df = pd.read_csv(path)
    df.columns = ERP_COLUMNS  # assume fixed column order, no header validation
    df["amount"] = df["debit"].fillna(0) - df["credit"].fillna(0)
    df["posting_date"] = pd.to_datetime(df["posting_date"])
    return df


def load_bank_data():
    path = load_latest_file(BANK_EXPORT_DIR, "bank_stmt_")
    df = pd.read_csv(path, skiprows=4)  # bank file has 4 header rows, hardcoded
    df.columns = BANK_COLUMNS
    df["amount"] = df["credit"].fillna(0) - df["debit"].fillna(0)
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")  # assumes US date format
    return df


def reconcile(erp_df, bank_df):
    unmatched_erp = []
    unmatched_bank = []
    matched = []

    bank_used = set()

    for _, erp_row in erp_df.iterrows():
        found = False
        for idx, bank_row in bank_df.iterrows():
            if idx in bank_used:
                continue
            if (erp_row["reference"] == bank_row["reference_no"] and
                    abs(erp_row["amount"] - bank_row["amount"]) <= MATCH_TOLERANCE):
                matched.append({
                    "erp_ref": erp_row["reference"],
                    "bank_ref": bank_row["reference_no"],
                    "erp_amount": erp_row["amount"],
                    "bank_amount": bank_row["amount"],
                    "delta": erp_row["amount"] - bank_row["amount"]
                })
                bank_used.add(idx)
                found = True
                break
        if not found:
            unmatched_erp.append(erp_row.to_dict())

    for idx, bank_row in bank_df.iterrows():
        if idx not in bank_used:
            unmatched_bank.append(bank_row.to_dict())

    return matched, unmatched_erp, unmatched_bank


def send_alert(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "recon-bot@acme.com"
    msg["To"] = NOTIFY_EMAIL
    with smtplib.SMTP(SMTP_SERVER) as s:
        s.sendmail("recon-bot@acme.com", [NOTIFY_EMAIL], msg.as_string())


def main():
    today = datetime.date.today().strftime("%Y%m%d")
    output_path = os.path.join(RECONCILED_OUTPUT, f"recon_{today}.xlsx")

    try:
        erp_df = load_erp_data()
        bank_df = load_bank_data()
    except FileNotFoundError as e:
        send_alert("RECON BOT: Missing input file", str(e))
        return

    matched, unmatched_erp, unmatched_bank = reconcile(erp_df, bank_df)

    with pd.ExcelWriter(output_path) as writer:
        pd.DataFrame(matched).to_excel(writer, sheet_name="Matched", index=False)
        pd.DataFrame(unmatched_erp).to_excel(writer, sheet_name="Unmatched_ERP", index=False)
        pd.DataFrame(unmatched_bank).to_excel(writer, sheet_name="Unmatched_Bank", index=False)

    total = len(erp_df)
    match_rate = len(matched) / total if total > 0 else 0

    print(f"Reconciliation complete: {len(matched)}/{total} matched ({match_rate:.1%})")
    print(f"Unmatched ERP: {len(unmatched_erp)} | Unmatched Bank: {len(unmatched_bank)}")
    print(f"Output: {output_path}")

    if match_rate < 0.95:
        send_alert(
            f"RECON BOT: Low match rate {match_rate:.1%} on {today}",
            f"Only {len(matched)} of {total} ERP entries matched.\nUnmatched ERP: {len(unmatched_erp)}\nUnmatched Bank: {len(unmatched_bank)}\nSee: {output_path}"
        )


if __name__ == "__main__":
    main()
