from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import csv

options = Options()
options.headless = False  # headless=False helps debug modals
driver = webdriver.Chrome(options=options)
driver.get("https://realta.ca/proprietes/")

time.sleep(5)  # wait for page and modals to load

# -----------------------
# Close email subscription modal if present
# -----------------------
try:
    email_modal = driver.find_element(By.CSS_SELECTOR, "div.elementor-widget-wrap.elementor-element-populated")
    driver.execute_script("arguments[0].style.display='none';", email_modal)
    print("Email modal hidden")
except:
    print("Email modal not found")

# -----------------------
# Close cookie consent modal if present
# -----------------------
try:
    cookie_modal_close = driver.find_element(By.CSS_SELECTOR, "div.cmplz-cookiebanner .cmplz-close")
    driver.execute_script("arguments[0].click();", cookie_modal_close)
    print("Cookie modal closed")
except:
    print("Cookie modal not found")

# -----------------------
# Scroll and click "Charger plus" loop
# -----------------------
last_height = driver.execute_script("return document.body.scrollHeight")

while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)  # wait for new results to load

    # check if "Charger plus" button exists
    try:
        button = driver.find_element(By.CSS_SELECTOR, "button.si-button.load-next-page")
        driver.execute_script("arguments[0].scrollIntoView(true);", button)
        driver.execute_script("arguments[0].click();", button)
        print("Clicked 'Charger plus'")
        time.sleep(2)
    except:
        print("No more 'Charger plus' button")

    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        print("Reached bottom of page")
        break
    last_height = new_height

# -----------------------
# Now parse the listings
# -----------------------
from bs4 import BeautifulSoup
html = driver.page_source
soup = BeautifulSoup(html, "html.parser")

listings = []
for card in soup.select("div.si-label-group"):
    try:
        address = card.select_one("div.si-city").get_text(strip=True)
        address_line = card.select_one("div.si-address").get_text(strip=True)
        price_raw = card.find_next_sibling("div", class_="si-price").get_text(strip=True)
        price_clean = price_raw.replace("\u202f", "").replace("\xa0", "").replace("$", "").strip()
        price_int = int(price_clean)
        print(address, "-", address_line, "-", price_int)
        listings.append({"address": f"{address} - {address_line}", "price": price_int})
    except:
        continue  # skip unparseable entries

# Export to CSV
with open("listings.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["address", "price"])
    writer.writeheader()
    writer.writerows(listings)

print(f"Exported {len(listings)} listings to listings.csv")

driver.quit()
