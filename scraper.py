import requests
from bs4 import BeautifulSoup
import pandas as pd
import datetime

def scrape_health_news():
    print("Starting scraper...")
    # For this example, we'll target a generic health news aggregator or WHO page
    # (We will need to update this URL to a specific target later)
    url = "https://news.un.org/en/news/topic/health" 
    
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # We will store our scraped data here
    scraped_data = []
    
    # This finds article titles (You will need to inspect your target website to get the exact HTML tags)
    headlines = soup.find_all('h1') # Just an example tag
    
    for headline in headlines:
        text = headline.get_text(strip=True)
        if text:
            scraped_data.append({
                "Date": datetime.date.today(),
                "Headline": text
            })
            
    # Save to a CSV file (This fulfills your "Dataset" rubric requirement!)
    df = pd.DataFrame(scraped_data)
    df.to_csv("health_data.csv", index=False)
    print(f"Scraped {len(scraped_data)} headlines and saved to health_data.csv!")

if __name__ == "__main__":
    scrape_health_news()
