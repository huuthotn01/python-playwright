# Related commands:
# playwright codegen https://mail.google.com/
# python3 codegen.py


import re
import time
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://accounts.google.com/v3/signin/identifier?continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&emr=1&followup=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&ifkv=AdBytiNlUMHSLKQJMxE85a0lhwXazpUzucL8Ku-C23jy5UisPn8ixXs8RIu6ILPC6iYwtVQUGmzF&osid=1&passive=1209600&service=mail&flowName=GlifWebSignIn&flowEntry=ServiceLogin&dsh=S842464427%3A1752835145001223")
    page.get_by_role("textbox", name="Email or phone").click()
    page.get_by_role("textbox", name="Email or phone").fill("test.playwright.99@gmail.com")
    page.get_by_role("button", name="Next").click()
    page.get_by_role("textbox", name="Enter your password").click()
    page.get_by_role("textbox", name="Enter your password").fill("testplaywright123")
    page.get_by_role("button", name="Next").click()

    time.sleep(10) # add timeout to see the result

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
