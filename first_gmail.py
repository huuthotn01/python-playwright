"""
    Login to Gmail account, click the first mail in Gmail list and copy content to clipboard
"""

import os
from pathlib import Path
from playwright.sync_api import Playwright, sync_playwright, expect

def run(playwright: Playwright) -> None:
    """
    Launches Chromium with a persistent context, navigates to Gmail,
    opens the first email, and copies its content to the clipboard.
    """
    # Define a path for the user data directory.
    # This will store cookies and session data to keep you logged in.
    user_data_dir = Path(os.path.expanduser("~")) / ".playwright_gmail_session"
    print(f"Using user data directory: {user_data_dir}")

    # Launch the browser with a persistent context
    context = playwright.chromium.launch_persistent_context(
        args= ["--disable-blink-features=AutomationControlled"],
        user_data_dir=user_data_dir,
        headless=False,
        channel="chrome",  # Use the stable Chrome channel
    )
    
    # Grant permissions to use the clipboard
    context.grant_permissions(["clipboard-read", "clipboard-write"])

    page = context.new_page()

    # Go to Gmail
    page.goto("https://mail.google.com/")

    # --- Login Steps (only needed the first time) ---
    # The browser will be logged in on subsequent runs if the user data is saved.
    try:
        # Check if login is required by looking for the email input field
        email_input = page.get_by_label("Email or phone")
        if email_input.is_visible(timeout=5000):
            print("Login required. Please enter your credentials.")
            # IMPORTANT: Replace with your actual email and consider a secure way to handle your password
            email_input.fill("test.playwright.99@gmail.com")
            page.get_by_role("button", name="Next").click()

            # Fill in your password
            page.get_by_label("Enter your password").fill("testplaywright123")
            page.get_by_role("button", name="Next").click()
            print("Login successful.")
        else:
            print("Already logged in.")
            
    except Exception:
        print("Already logged in or login form not found.")


    # --- Open the First Email ---
    # Wait for the inbox to load. A reliable way is to wait for the compose button.
    print("Waiting for inbox to load...")
    expect(page.get_by_text("Compose")).to_be_visible(timeout=60000) # reduce timeout to 10s for faster processing
    print("Inbox loaded.")

    # The selector for the first email in the primary tab.
    # This targets the first row in the main email table.
    first_email_selector = 'table[aria-readonly="true"] > tbody > tr:first-child'
    
    try:
        print("Locating the first email...")
        first_email = page.locator(first_email_selector)
        expect(first_email).to_be_visible()
        first_email.click()
        print("Successfully clicked on the first email.")

        # --- Copy Email Content to Clipboard ---
        # Wait for the email content to load. This selector targets the main body of the opened email.
        # Gmail's structure can be complex; this selector targets a common container for the email content.
        email_body_selector = 'div[role="listitem"]'
        
        print("Waiting for email content to load...")
        email_body_element = page.locator(email_body_selector).last
        expect(email_body_element).to_be_visible()
        
        email_text = email_body_element.inner_text()
        
        if email_text:
            # Use page.evaluate to run JavaScript that writes to the clipboard
            page.evaluate('(text) => navigator.clipboard.writeText(text)', email_text)
            print("\n--- Email content successfully copied to clipboard! ---")
            # You can optionally print the first few hundred characters to verify
            print("Copied content (first 300 chars):")
            print(email_text[:300] + "...")
        else:
            print("Could not extract any text from the email body.")

    except Exception as e:
        print(f"An error occurred: {e}")
        print("Could not open the first email or copy its content. The Gmail UI might have changed.")

    # Keep the browser open for a while to see the result
    print("\nScript finished. Browser will close in 60 seconds.")
    page.wait_for_timeout(60000) # for your observation

    # ---------------------
    context.close()

with sync_playwright() as playwright:
    run(playwright)
