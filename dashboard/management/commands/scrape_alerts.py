# dashboard/management/commands/scrape_alerts.py
import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from dashboard.models import OutbreakEvent
from datetime import datetime

class Command(BaseCommand):
    help = 'Scrapes live emergency and outbreak data from GDACS'

    def handle(self, *args, **kwargs):
        self.stdout.write("Initializing Web Scraper...")
        
        # Target URL: GDACS Live GeoRSS Feed
        url = 'https://www.gdacs.org/xml/rss.xml'
        
        try:
            response = requests.get(url)
            # Parse the XML data using BeautifulSoup
            soup = BeautifulSoup(response.content, 'xml')
            
            items = soup.find_all('item')
            new_events = 0
            
            for item in items:
                title = item.title.text if item.title else "Unknown Alert"
                description = item.description.text if item.description else ""
                
                # Extract coordinates
                geo_point = item.find('georss:point')
                if geo_point:
                    coords = geo_point.text.split()
                    lat = float(coords[0])
                    lng = float(coords[1])
                else:
                    continue # Skip if no coordinates for the globe
                
                # Determine Severity based on keywords in the title/desc
                # Make the title and description lowercase for easy scanning
                text_to_scan = f"{title} {description}".lower()
                
                # Upgraded Threat Detection Logic
                keywords = "INFO" # Default
                
                # CRITICAL triggers (Red)
                if any(word in text_to_scan for word in ['red', 'epidemic', 'tsunami', 'volcano', 'magnitude 6', 'magnitude 7', 'extreme', 'outbreak']):
                    keywords = "CRITICAL"
                # WARNING triggers (Orange)
                elif any(word in text_to_scan for word in ['orange', 'flood', 'earthquake', 'cyclone', 'hurricane', 'wildfire', 'storm', 'magnitude 5']):
                    keywords = "WARNING"
                # WATCH triggers (Yellow/Green)
                elif any(word in text_to_scan for word in ['green', 'drought', 'moderate']):
                    keywords = "WATCH"

                # Save to database ONLY if it doesn't already exist (prevent duplicates)
                obj, created = OutbreakEvent.objects.get_or_create(
                    headline=title[:255],
                    lat=lat,
                    lng=lng,
                    defaults={'location': 'Global Scan', 'keywords': keywords}
                )
                
                if created:
                    new_events += 1
            
            self.stdout.write(self.style.SUCCESS(f"Scrape Complete! {new_events} new threats logged into Sentinel Database."))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Scraping failed: {e}"))
