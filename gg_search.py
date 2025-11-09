import time
import os
from pathlib import Path
from playwright.sync_api import Playwright, sync_playwright, expect

def run(playwright: Playwright) -> None:
    # Launch the browser with a persistent context
    context = playwright.chromium.launch(
        args= ["--disable-blink-features=AutomationControlled"],
        headless=False,
        channel="chrome",  # Use the stable Chrome channel
    )

    page = context.new_page()

    # Go to Google
    ## For convention and easy to use, we use English language
    page.goto("https://www.google.com/?hl=en")

    # Read question from `gg_search_input.txt`
    INPUT_FILE_NAME = "gg_search_input.txt"
    with open(INPUT_FILE_NAME) as file:
        search_string = file.read()

    # Locate search bar and input search string
    search_bar_input_selector = "textarea[aria-label='Search']"
    search_bar_input = page.locator(search_bar_input_selector)
    expect(search_bar_input).to_be_visible(timeout=5000)
    search_bar_input.fill(search_string)

    # Press Enter to search
    page.keyboard.press("Enter")

    page_counter = 1
    # Get <html> content and save to corresponding file based on `page_counter`
    # Iterate through the result pages
    while True:
        # Wait for result page to be fully loaded
        time.sleep(5)
        search_result_html = page.content()
        result_file_name = f'gg_search_output_{str(page_counter)}.txt'
        with open(result_file_name, "w") as f:
            f.write(search_result_html)
        next_page_button_locator = "tbody > tr > td > a > span:has-text('Next')"
        try:
            next_page_button = page.locator(next_page_button_locator)
            next_page_button.click()
            page_counter += 1
        except Exception(e):
            print("The end of the results.", e)
            break

with sync_playwright() as playwright:
    run(playwright)