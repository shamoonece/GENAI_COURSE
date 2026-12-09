from playwright.sync_api import sync_playwright

# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=False)
#     page = browser.new_page()
#     page.goto("https://www.google.com")
#     page.screenshot(path="google.png")
#     browser.close()

browser = sync_playwright().start().chromium.launch(headless=True)
page = browser.new_page()

#Navigation
page.goto("https://www.accuweather.com/en/in/bengaluru/204108/weather-forecast/204108")
page.screencast(path="full_forecast.png")

# clicking 
page.click("text=Full Forecast")
page.screencast(path="full_forecast.png")

# typing
page.fill("input[nae='q']","playwright")
page.press("input[name='q']","Enter")
page.screencast(path="search_results.png")

# waiting for elements
page.wait_for_selector("text=playwright: Fast and reliable end-to-end testing")
page.screencast(path="search_results_loaded.png")

#Extracting the data
title = page.title()
print(f"Page Title: {title}")
browser.close()