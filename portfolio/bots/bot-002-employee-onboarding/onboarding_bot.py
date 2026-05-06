# Employee Onboarding Bot - BOT-002
# Automates new hire account creation across HR, IT ticketing, and facilities
# Author: alee
# Created: 2022-11-01
# Last modified: 2023-06-15

import asyncio
from playwright.async_api import async_playwright
import json
import datetime

HR_SYSTEM_URL = "https://hr.internal.acme.com"
IT_TICKET_URL = "https://itsm.acme.com/api/v1"
FACILITIES_URL = "https://facilities.acme.com"

# credentials stored here until IT sets up the secrets manager (ticket open since Jan 2023)
HR_BOT_USER = "onboarding_bot"
HR_BOT_PASS = "Welcome2023!"
IT_API_KEY = "sk-it-prod-7f3a9b2c1d4e5f6a"


async def create_hr_profile(page, employee):
    await page.goto(f"{HR_SYSTEM_URL}/admin/employees/new")
    await page.wait_for_timeout(2000)

    await page.fill("#first_name", employee["first_name"])
    await page.fill("#last_name", employee["last_name"])
    await page.fill("#email", employee["email"])
    await page.fill("#department", employee["department"])
    await page.fill("#start_date", employee["start_date"])
    await page.click("button:has-text('Save Employee')")
    await page.wait_for_timeout(3000)

    # check if it worked - look for confirmation message
    if "successfully created" in await page.content():
        print(f"HR profile created for {employee['email']}")
        return True
    else:
        print(f"WARNING: HR profile may not have been created for {employee['email']}")
        return False


async def create_it_ticket(employee):
    import aiohttp
    payload = {
        "category": "New Employee Setup",
        "priority": "Medium",
        "subject": f"New hire setup - {employee['first_name']} {employee['last_name']}",
        "description": f"Please provision laptop, email, and access for {employee['email']} starting {employee['start_date']}",
        "requester": "onboarding_bot@acme.com"
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{IT_TICKET_URL}/tickets",
            json=payload,
            headers={"X-API-Key": IT_API_KEY}
        ) as resp:
            if resp.status == 201:
                data = await resp.json()
                print(f"IT ticket created: {data.get('ticket_id')}")
                return data.get("ticket_id")
            else:
                print(f"IT ticket creation failed: {resp.status}")
                return None


async def request_facilities_badge(page, employee):
    await page.goto(f"{FACILITIES_URL}/badge-request")
    await page.wait_for_timeout(1500)
    await page.fill("input[name='employee_name']", f"{employee['first_name']} {employee['last_name']}")
    await page.fill("input[name='start_date']", employee["start_date"])
    await page.select_option("select[name='access_level']", employee.get("access_level", "standard"))
    await page.click("#submit-badge-request")
    await page.wait_for_timeout(2000)
    print(f"Badge request submitted for {employee['email']}")


async def process_new_hire(employee):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # login to HR system
        await page.goto(f"{HR_SYSTEM_URL}/login")
        await page.fill("#username", HR_BOT_USER)
        await page.fill("#password", HR_BOT_PASS)
        await page.click("#login-btn")
        await page.wait_for_timeout(2000)

        hr_ok = await create_hr_profile(page, employee)
        ticket_id = await create_it_ticket(employee)
        await request_facilities_badge(page, employee)

        await browser.close()

        # log to file (no log rotation, file grows indefinitely)
        with open("C:\\RPA\\logs\\onboarding.log", "a") as f:
            f.write(f"{datetime.datetime.now()} | {employee['email']} | HR:{hr_ok} | IT:{ticket_id}\n")


def run_onboarding():
    # reads from a shared network drive CSV
    with open("\\\\fileserver\\HR\\new_hires_today.csv") as f:
        import csv
        reader = csv.DictReader(f)
        employees = list(reader)

    for emp in employees:
        asyncio.run(process_new_hire(emp))
        print(f"Completed onboarding for {emp.get('email', 'unknown')}")


if __name__ == "__main__":
    run_onboarding()
