import argparse
import sys

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

URL = "https://www.cricbuzz.com"
TIMEOUT_MS = 15_000      # maximum time to wait for the score
SCREENSHOT = "score.png"


def get_score_locator(page, pickLocator):
    # TEMPORARY: this is the "Live Scores" nav link, so the script will print
    # "Live Scores". Re-pick the actual score with --inspect and replace this line.
    return page.get_by_role("link", name=pickLocator).first


def main():
    parser = argparse.ArgumentParser(description="Print the latest Cricbuzz score")
    parser.add_argument("--headless", action="store_true",
                        help="run without a visible browser window")
    parser.add_argument("--inspect", action="store_true",
                        help="open the page and the Playwright Inspector to find a locator")
    args = parser.parse_args()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=args.headless)
        context = browser.new_context(viewport={"width": 1366, "height": 900})
        page = context.new_page()
        page.goto(URL, wait_until="domcontentloaded")

        if args.inspect:
            page.pause()     # opens the Inspector; close it to finish
            browser.close()
            return

        score = page.get_by_role("link", name="Live Scores").first
        try:
            score.wait_for(state="visible", timeout=TIMEOUT_MS)   # waits, no sleep() 
            score.click()
        except PlaywrightTimeout:
            print(f"1 Score element not visible within {TIMEOUT_MS // 1000}s.")
            page.screenshot(path="debug.png")
            browser.close()
            sys.exit(1)

        text = score.inner_text().strip()
        print(f"{text}")

        score = page.get_by_role("link", name="Scorecard |").first
        try:
            score.wait_for(state="visible", timeout=TIMEOUT_MS)   # waits, no sleep() 
            score.click()
        except PlaywrightTimeout:
            print(f"2 Score element not visible within {TIMEOUT_MS // 1000}s.")
            page.screenshot(path="debug.png")
            browser.close()
            sys.exit(1)

        print(f"ScoreCard")

        score = page.get_by_text("Day 1: Stumps - Australia opt").first
        try:
            score.wait_for(state="visible", timeout=TIMEOUT_MS)   # waits, no sleep() 
            score.click()
        except PlaywrightTimeout:
            print(f"2 Score element not visible within {TIMEOUT_MS // 1000}s.")
            page.screenshot(path="debug.png")
            browser.close()
            sys.exit(1)

        print(score.inner_text().strip())

        page.screenshot(path=SCREENSHOT)
        print(f"Screenshot saved to {SCREENSHOT}")

        browser.close()


if __name__ == "__main__":
    main()