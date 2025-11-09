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
        args=["--disable-blink-features=AutomationControlled"],
        headless=False,
        channel="chrome",  # Use the stable Chrome channel
    )
    
    # Grant permissions to use the clipboard
    context.grant_permissions(["clipboard-read", "clipboard-write"])

    page = context.new_page()

    # Go to Gemini
    page.goto("https://gemini.google.com/search")
    
    # --- Login Steps (only needed the first time) ---
    # The browser will be logged in on subsequent runs if the user data is saved.
    signin_button = page.locator('a[aria-label="Sign in"]')
    try: 
        expect(signin_button).to_be_visible()
        signin_button.click()
        time.sleep(5)
        email_input = page.get_by_label("Email or phone")
        email_input.fill("test.playwright.99@gmail.com")
        page.get_by_role("button", name="Next").click()

        # Fill in your password
        page.get_by_label("Enter your password").fill("testplaywright123")
        page.get_by_role("button", name="Next").click()
        print("Login successful.")
    except Exception as e:
        print("Already logged in")

    # check if recent conversations exist by checking element class 'conversation-container'
    recent_conversations = page.locator(".conversation-container").all()
    for idx, conversation in enumerate(recent_conversations):
        conversation.click()
        # wait for the copy button
        response_content = page.locator('message-content').last
        expect(response_content).to_be_visible()
        response = response_content.inner_text()
        with open(f'text_{idx + 1}.md', "w") as f:
            f.write(response)
        page.goto("https://gemini.google.com/search")

    context.close()

with sync_playwright() as playwright:
    run(playwright)