"""
    Input question to Gemini, wait for response and copy to clipboard
"""

import re
import time
import os
from pathlib import Path
from playwright.sync_api import Playwright, sync_playwright, expect

def run(playwright: Playwright) -> None:
    # Define a path for the user data directory.
    # This will store cookies and session data.
    user_data_dir = Path(os.path.expanduser("~")) / ".playwright_gemini_session"
    print(f"Using user data directory: {user_data_dir}")

    # Launch the browser with a persistent context
    context = playwright.chromium.launch_persistent_context(
        user_data_dir,
        headless=False,
        channel="chrome",  # Use the stable Chrome channel
    )
    
    # Grant permissions to use the clipboard
    context.grant_permissions(["clipboard-read", "clipboard-write"])

    page = context.new_page()

    # Go to Gemini
    page.goto("https://gemini.google.com/app")
    
    # Read question from `gemini_prompt_input.txt`
    INPUT_FILE_NAME = "gemini_prompt_input.txt"
    with open(INPUT_FILE_NAME) as file:
        question = file.read()
    
    # Put question to question box
    question_input_selector = 'rich-textarea > div > p'
    question_input = page.locator(question_input_selector)
    expect(question_input).to_be_visible(timeout=5000)
    question_input.fill(question)

    # Click Send button
    send_btn_selector = 'mat-icon[fonticon="send"]'
    send_btn = page.locator(send_btn_selector)
    send_btn.click()

    # Wait for Gemini to complete loading the answer
    loading_answer_btn_selector = 'mat-icon[fonticon="stop"]'
    loading_answer_btn = page.locator(loading_answer_btn_selector)
    ## Expect the loading icon appears as it's the sign of Gemini thinking and loading response
    expect(loading_answer_btn).to_be_visible(timeout=10000)
    ## After loading icon appears, wait until it disappears
    while loading_answer_btn.is_visible():
        pass
    print("Gemini done answering!")

    # Get answer from Gemini to clipboard
    gemini_answers_selector = 'model-response'
    gemini_answers = page.query_selector_all(gemini_answers_selector)
    latest_answer_element = gemini_answers[-1]
    latest_answer = latest_answer_element.inner_text()

    # Copy answer to clipboard
    page.evaluate('(text) => navigator.clipboard.writeText(text)', latest_answer)
    print("\n--- Email content successfully copied to clipboard! ---")
    print(f'The whole answer from Gemini is: {latest_answer}')

    print("\nScript finished. Browser will close in 10 seconds.")
    page.wait_for_timeout(10000)

    context.close()

with sync_playwright() as playwright:
    run(playwright)