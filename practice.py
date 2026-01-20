import time
import os
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

# Use a raw string 'r' to avoid escape sequence errors
service = Service(executable_path=r'C:\Program Files (x86)\chromedriver.exe')
driver = webdriver.Chrome(service=service)

driver.get("https://finance.yahoo.com/?guccounter=1&guce_referrer=aHR0cHM6Ly93d3cuZ29vZ2xlLmNvbS8&guce_referrer_sig=AQAAAMX1fe44xC_N_S_VVscRwJj1qua7gF7uL-L_BZbEXg7x5hvQa7pARIIefzgxNn1MHe-1o-qhXinHqFN5py4lXeaRwucJMF191NBwo1wzuqiQgSLqJXXAfYzyp79R6jyHrF7Mhp0_iGsty4bAJUAF_g3KBMeRcyH-54dl2Lsi-RAf")

wait = WebDriverWait(driver, 10)
ACCEPT = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Az összes elfogadása')]")))
ACCEPT.click()

WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "here"))
)

link = driver.find_element(By.PARTIAL_LINK_TEXT, "here")
link.click()

WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "Trending tickers"))
)

trending_tickers_link = driver.find_element(By.PARTIAL_LINK_TEXT, "Trending tickers")
trending_tickers_link.click()

WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "52 Week Gainers"))
)

Top_52_week_gainers = driver.find_element(By.PARTIAL_LINK_TEXT, "52 Week Gainers")
Top_52_week_gainers.click()

wait.until(EC.presence_of_element_located((By.XPATH, "//tr[@data-testid='data-table-v2-row']")))
driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
time.sleep(2)
stocks = driver.find_elements(By.XPATH, "//tr[@data-testid='data-table-v2-row']")
page_number = page_count = driver.find_element(By.CLASS_NAME, "total.yf-c259ju")
total_pages_text = page_number.text
first = int((total_pages_text.split()[0]).split("-")[-1])
last = int((total_pages_text.split()[-1]))
print(f"Total stocks found: {len(stocks)} , first {first}, last {last}\n")
next_page = driver.find_element(By.CLASS_NAME, "buttons.yf-c259ju").find_element(By.XPATH, ".//button[3]")
next_page.click()
page_number = driver.find_element(By.CLASS_NAME, "total.yf-c259ju")
total_pages_text = page_number.text
first = int((total_pages_text.split()[0]).split("-")[-1])
last = int((total_pages_text.split()[-1]))
file_path = r"D:\blah blah\stocks.csv"
while first < last:
    # 1. Re-find the next_page button INSIDE the loop
    # Use the data-testid for better stability
    next_page = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@data-testid='next-page-button']")))
    
    # 2. Click the button
    try:
        driver.execute_script("arguments[0].click();", next_page)
    except Exception as e:
        print(f"Error clicking next page button: {e}")
        print(f"Progress: {first} of {last}")
        break
    
    # 3. Wait for the new data to load
    # Pro-tip: Wait for the table rows to refresh or use a short sleep
    time.sleep(5)  # Simple wait; can be replaced with a more robust wait
    wait.until(EC.presence_of_element_located((By.XPATH, "//tr[@data-testid='data-table-v2-row']")))
    
    # 4. Scroll for lazy loading
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(5)  # Simple wait; can be replaced with a more robust wait
    
    # 5. Re-find stocks and update 'first' count
    try:
        stocks = driver.find_elements(By.XPATH, "//tr[@data-testid='data-table-v2-row']")
        page_number = driver.find_element(By.CLASS_NAME, "total.yf-c259ju")
    except Exception as e:
        print(f"Error finding stocks or page number: {e}")
        break
    total_pages_text = page_number.text
    first = int((total_pages_text.split()[0]).split("-")[-1])
    if not os.path.exists(file_path):
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Symbol", "Price", "Change", "Percent Change", "Volume", "Market Cap"])

    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for stock in stocks:
            symbol = stock.find_element(By.XPATH, ".//td[1]//a").text
            price = stock.find_element(By.XPATH, ".//td[4]").text
            change = stock.find_element(By.XPATH, ".//td[5]").text
            percent_change = stock.find_element(By.XPATH, ".//td[6]").text
            volume = stock.find_element(By.XPATH, ".//td[7]").text
            market_cap = stock.find_element(By.XPATH, ".//td[9]").text

            print(f"Symbol: {symbol}, Price: {price}, Change: {change}, % Change: {percent_change}, Volume: {volume}, Market Cap: {market_cap}")

            # Write as CSV row
            writer.writerow([symbol, price, change, percent_change, volume, market_cap])

print(f"Last page reached: {first}")
time.sleep(5)
driver.quit()