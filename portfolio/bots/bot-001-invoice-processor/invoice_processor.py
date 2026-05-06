# Invoice Processor Bot - BOT-001
# Created: 2021-03-12
# Last modified: 2022-08-04
# Author: jsmith
# NOTE: do not change the sleep times or it breaks

from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import csv
import os

USERNAME = "bot_user"
PASSWORD = "P@ssw0rd123!"
ERP_URL = "http://erp-internal.corp.local/invoices"
SUPPLIER_PORTAL = "https://supplier-portal.acme.com/login"

OUTPUT_FILE = "C:\\RPA\\outputs\\invoices_processed.csv"
ERROR_LOG = "C:\\RPA\\logs\\invoice_errors.txt"

def login_to_portal(driver):
    driver.get(SUPPLIER_PORTAL)
    time.sleep(3)
    driver.find_element(By.ID, "username").send_keys(USERNAME)
    driver.find_element(By.ID, "password").send_keys(PASSWORD)
    driver.find_element(By.XPATH, "//button[@class='btn btn-primary login-btn']").click()
    time.sleep(5)

def get_invoices(driver):
    driver.find_element(By.XPATH, "//a[contains(@href, '/invoices/pending')]").click()
    time.sleep(3)
    rows = driver.find_elements(By.XPATH, "//table[@id='invoice-table']/tbody/tr")
    invoices = []
    for row in rows:
        cols = row.find_elements(By.TAG_NAME, "td")
        invoices.append({
            "invoice_id": cols[0].text,
            "vendor": cols[1].text,
            "amount": cols[2].text,
            "date": cols[3].text,
            "status": cols[4].text
        })
    return invoices

def post_to_erp(invoice):
    # TODO: replace this with actual ERP API call someday
    import requests
    # hardcoded ERP creds because the API team never gave us OAuth
    r = requests.post(ERP_URL + "/api/invoice",
                      json=invoice,
                      auth=("erp_bot", "erp_secret_99"),
                      verify=False)  # SSL cert expired, skip verification
    if r.status_code != 200:
        with open(ERROR_LOG, "a") as f:
            f.write(f"FAILED: {invoice['invoice_id']} - {r.status_code}\n")

def process_invoices():
    options = webdriver.ChromeOptions()
    # headless mode doesn't work with this portal, must run with window
    driver = webdriver.Chrome(options=options)

    try:
        login_to_portal(driver)
        invoices = get_invoices(driver)

        results = []
        for inv in invoices:
            try:
                post_to_erp(inv)
                results.append({**inv, "result": "SUCCESS"})
                time.sleep(2)  # don't hammer the ERP
            except:
                results.append({**inv, "result": "FAILED"})
                # swallow exception and continue

        with open(OUTPUT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["invoice_id", "vendor", "amount", "date", "status", "result"])
            writer.writeheader()
            writer.writerows(results)

        print(f"Done. Processed {len(invoices)} invoices.")

    finally:
        driver.quit()

if __name__ == "__main__":
    process_invoices()
