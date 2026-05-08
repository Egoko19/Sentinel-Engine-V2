import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import urllib.parse
import os

# ==========================================
# SENTINEL ENGINE V2.0 - PROFESSIONAL EDITION
# ==========================================

def display_banner():
    """Terminal UI Banner"""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 60)
    print(" 🚀 SENTINEL ENGINE V2.0 - AUTONOMOUS DATA ACQUISITION")
    print(" Developed by Zentho Media")
    print("=" * 60)

def get_target_parameters():
    """Gets target inputs dynamically from the user"""
    industry = input("[?] Enter Target Industry/Niche (e.g., Software Agencies): ").strip()
    city = input("[?] Enter Target City (e.g., Köhn): ").strip()
    country = input("[?] Enter Target Country (e.g., Germany): ").strip()
    return industry, city, country

def setup_driver():
    """Configures the Chrome WebDriver"""
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument("--headless") # Enable for background processing
    options.add_argument("--disable-notifications")
    return webdriver.Chrome(options=options)

def run_sentinel():
    display_banner()
    
    # 1. Get User Input
    industry, city, country = get_target_parameters()
    search_query = f"{industry} in {city}, {country}"
    print(f"\n[*] Initializing search sequence for: '{search_query}'...")
    
    # 2. Build Direct Search URL (Bypasses the search box bug completely)
    encoded_query = urllib.parse.quote_plus(search_query)
    target_url = f"https://www.google.com/maps/search/{encoded_query}"
    
    # 3. Start Browser
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)
    
    try:
        driver.get(target_url)
        print("[*] Connection established. Mapping data...")
        
        # Wait for the results to load (hfpxzc is the class name for map pins/results)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "hfpxzc")))
        time.sleep(3) # Extra buffer for elements to fully render
        
        results = driver.find_elements(By.CLASS_NAME, "hfpxzc")[:10] # Top 10 results
        
        if not results:
            print("[-] No valid leads found for this query.")
            return

        leads_data = []
        print(f"[+] Found {len(results)} potential targets. Initiating extraction...\n")
        
        # 4. Extract Data
        for index, item in enumerate(results, start=1):
            try:
                # Scroll to element to ensure visibility
                driver.execute_script("arguments[0].scrollIntoView();", item)
                item.click()
                time.sleep(2.5) # Wait for the side panel to load
                
                # Fetch Name
                biz_name = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "DUwDvf"))).text
                
                # Fetch Phone
                try:
                    biz_phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id^='phone:tel']").text
                except: 
                    biz_phone = "Not Listed"
                
                # Fetch Website
                try:
                    biz_web = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']").text
                except: 
                    biz_web = "No Website"
                
                # Store Data
                leads_data.append({
                    "Target ID": f"TGT-{index:03d}",
                    "Company Name": biz_name,
                    "Phone Number": biz_phone,
                    "Website": biz_web,
                    "Location": f"{city}, {country}"
                })
                print(f"  [+] Extracted: {biz_name}")
                
            except Exception as e:
                print(f"  [-] Skipped a target due to rendering timeout.")
                continue

        # 5. Export Data
        if leads_data:
            df = pd.DataFrame(leads_data)
            filename = f"Sentinel_Leads_{city.replace(' ', '')}.csv"
            df.to_csv(filename, index=False)
            print("\n" + "=" * 60)
            print(f" 💾 MISSION ACCOMPLISHED: Data successfully saved to '{filename}'")
            print("=" * 60)

    except Exception as e:
        print(f"\n[!] CRITICAL SYSTEM ERROR: {e}")
    finally:
        driver.quit()

# Execute Engine
if __name__ == "__main__":
    run_sentinel()