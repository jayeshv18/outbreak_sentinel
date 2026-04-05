import requests
from bs4 import BeautifulSoup
import pandas as pd
import schedule
import time
from datetime import datetime
import os

# 1. Define the scraping function
def mine_outbreak_data():
    print(f"\n[{datetime.now()}] Initiating Web Scrape...")
    
    # Updated Target URL: World Health Organization (WHO) News
    url = "https://www.who.int/news" 
    
    # Upgraded headers to better mimic a real human browser
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    scraped_data = []
    
    try:
        # Fetch the webpage
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Check if the website blocked us
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Smart Scraping: WHO and most news sites use a mix of heading tags for news.
        headlines = soup.find_all(['h2', 'h3', 'h4', 'p']) 
        
        for item in headlines:
            text = item.get_text(strip=True)
            # Filter out UI elements (like "Navigation") by requiring the text to be a proper sentence
            if text and len(text) > 30: 
                scraped_data.append({
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Source": "WHO",
                    "Headline": text
                })
        
        # 2. Save the dataset dynamically
        if scraped_data:
            # We use a set to remove duplicate headlines before saving
            unique_data = [dict(t) for t in {tuple(d.items()) for d in scraped_data}]
            
            df = pd.DataFrame(unique_data)
            filename = "live_outbreak_dataset.csv"
            
            # If the file already exists, append to it without writing headers again
            if os.path.exists(filename):
                df.to_csv(filename, mode='a', header=False, index=False)
            else:
                df.to_csv(filename, mode='w', header=True, index=False)
                
            print(f"[{datetime.now()}] Success! Added {len(unique_data)} valid records to {filename}")
        else:
            print(f"[{datetime.now()}] Warning: No valid headlines found. The website might have changed its structure.")

    except requests.exceptions.HTTPError as err:
        print(f"[{datetime.now()}] HTTP Error: {err}. The website might be down or changed its URL.")
    except Exception as e:
        print(f"[{datetime.now()}] Error during scraping: {e}")

# 3. The Automation Engine
print("Outbreak Sentinel Scraper is now ACTIVE.")
print("Running initial scrape...")
mine_outbreak_data()

# Set the script to run automatically every 6 hours
schedule.every(6).hours.do(mine_outbreak_data)

print("\nGoing to sleep. Will automatically wake up and scrape every 6 hours...")
print("Press Ctrl+C to stop the program.\n")

# Keep the script running forever
while True:
    schedule.run_pending()
    time.sleep(1)
