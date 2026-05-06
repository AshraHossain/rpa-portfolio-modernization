# Compliance Audit Bot - BOT-005
# Scrapes internal compliance portal and generates audit trail CSV
# Run on demand before quarterly audits
# Author: tpatel
# Created: 2021-09-30
# WARNING: portal was redesigned in Q3 2023, selectors may be broken
# If it stops working call tpatel ext 4821

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv
import datetime
import os

PORTAL_URL = "https://compliance-portal.acme.com"
PORTAL_USER = "audit_bot"
PORTAL_PASS = "Audit@2021"  # same as the shared audit account, ask tpatel for current

OUTPUT_DIR = "C:\\Audit\\Exports"
REQUIRED_CONTROLS = [
    "ACCESS_CTRL_001",
    "ACCESS_CTRL_002",
    "DATA_ENC_001",
    "INCIDENT_001",
    "PATCH_MGMT_001",
    "VENDOR_001",
]


def setup_driver():
    opts = webdriver.ChromeOptions()
    opts.add_argument("--window-size=1920,1080")
    # NOT headless - portal uses Captcha that we bypass by running visible
    # (do not question this, it works)
    driver = webdriver.Chrome(options=opts)
    driver.implicitly_wait(10)
    return driver


def login(driver):
    driver.get(PORTAL_URL)
    time.sleep(4)
    driver.find_element(By.ID, "userId").send_keys(PORTAL_USER)
    driver.find_element(By.ID, "userPassword").send_keys(PORTAL_PASS)
    # click the login button - selector broke after redesign, trying multiple
    try:
        driver.find_element(By.ID, "loginBtn").click()
    except:
        try:
            driver.find_element(By.CSS_SELECTOR, ".auth-btn.primary").click()
        except:
            driver.find_element(By.XPATH, "//button[text()='Log In']").click()
    time.sleep(5)


def navigate_to_controls(driver):
    # this path changed after portal upgrade, commenting old path
    # driver.find_element(By.LINK_TEXT, "Compliance Controls").click()
    driver.find_element(By.XPATH, "//nav//a[contains(@href, '/controls/framework')]").click()
    time.sleep(3)
    # filter to show only active controls
    try:
        driver.find_element(By.ID, "filter-active").click()
    except:
        pass  # filter might not exist in new version
    time.sleep(2)


def scrape_control(driver, control_id):
    try:
        # search for specific control
        search_box = driver.find_element(By.ID, "control-search")
        search_box.clear()
        search_box.send_keys(control_id)
        time.sleep(2)

        row = driver.find_element(By.XPATH, f"//tr[contains(.,'{control_id}')]")
        cells = row.find_elements(By.TAG_NAME, "td")

        return {
            "control_id": control_id,
            "name": cells[1].text if len(cells) > 1 else "N/A",
            "status": cells[2].text if len(cells) > 2 else "UNKNOWN",
            "last_tested": cells[3].text if len(cells) > 3 else "N/A",
            "owner": cells[4].text if len(cells) > 4 else "N/A",
            "evidence": cells[5].text if len(cells) > 5 else "N/A",
            "scraped_at": datetime.datetime.now().isoformat()
        }
    except Exception as e:
        print(f"Failed to scrape {control_id}: {e}")
        return {
            "control_id": control_id,
            "name": "SCRAPE_ERROR",
            "status": "UNKNOWN",
            "last_tested": "N/A",
            "owner": "N/A",
            "evidence": "N/A",
            "scraped_at": datetime.datetime.now().isoformat()
        }


def generate_audit_trail(results):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    today = datetime.date.today().strftime("%Y%m%d")
    output_file = os.path.join(OUTPUT_DIR, f"audit_trail_{today}.csv")

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["control_id", "name", "status", "last_tested", "owner", "evidence", "scraped_at"])
        writer.writeheader()
        writer.writerows(results)

    print(f"Audit trail written to {output_file}")
    return output_file


def check_compliance_status(results):
    failed = [r for r in results if r["status"] in ("NON_COMPLIANT", "UNKNOWN", "SCRAPE_ERROR")]
    if failed:
        print(f"\nWARNING: {len(failed)} controls with issues:")
        for f in failed:
            print(f"  - {f['control_id']}: {f['status']}")
    else:
        print("\nAll required controls COMPLIANT.")


def main():
    driver = setup_driver()
    results = []
    try:
        login(driver)
        navigate_to_controls(driver)

        for control_id in REQUIRED_CONTROLS:
            print(f"Scraping {control_id}...")
            result = scrape_control(driver, control_id)
            results.append(result)
            time.sleep(1)  # be polite

    finally:
        driver.quit()

    output_file = generate_audit_trail(results)
    check_compliance_status(results)
    print(f"\nDone. {len(results)} controls audited. Output: {output_file}")


if __name__ == "__main__":
    main()
