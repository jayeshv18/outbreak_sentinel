import pandas as pd
import spacy
import os
import time
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

def process_and_geocode_data():
    print("Loading NLP Model...")
    nlp = spacy.load("en_core_web_sm")
    
    # Initialize the Geocoder (Nominatim uses OpenStreetMap data for free)
    geolocator = Nominatim(user_agent="outbreak_sentinel_app")
    
    input_file = "live_outbreak_dataset.csv"
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    df = pd.read_csv(input_file)
    print(f"Loaded {len(df)} records. Extracting entities and coordinates...")

    extracted_locations = []
    extracted_keywords = []
    latitudes = []
    longitudes = []

    medical_keywords = ['cholera', 'covid', 'flu', 'virus', 'fever', 'outbreak', 'ebola', 'dengue', 'malaria', 'measles', 'polio']

    for text in df['Headline']:
        doc = nlp(str(text))
        
        # Extract location
        locations = [ent.text for ent in doc.ents if ent.label_ in ['GPE', 'LOC']]
        loc_string = locations[0] if locations else "Global" # Just take the first location found for simplicity
        extracted_locations.append(loc_string)
        
        # Extract keywords
        found_keywords = [word for word in medical_keywords if word in str(text).lower()]
        extracted_keywords.append(", ".join(found_keywords) if found_keywords else "General Health")

        # Geocoding: Convert location text to Lat/Lon
        if loc_string != "Global":
            try:
                location = geolocator.geocode(loc_string)
                if location:
                    latitudes.append(location.latitude)
                    longitudes.append(location.longitude)
                else:
                    latitudes.append(None)
                    longitudes.append(None)
            except GeocoderTimedOut:
                latitudes.append(None)
                longitudes.append(None)
            time.sleep(1) # Be polite to the free geocoding server
        else:
            latitudes.append(None)
            longitudes.append(None)

    df['Extracted_Location'] = extracted_locations
    df['Disease_Keywords'] = extracted_keywords
    df['Latitude'] = latitudes
    df['Longitude'] = longitudes

    # Drop rows where we couldn't find a specific location coordinate (cleans data for the map!)
    clean_df = df.dropna(subset=['Latitude', 'Longitude'])

    output_file = "processed_outbreak_data.csv"
    clean_df.to_csv(output_file, index=False)
    
    print("\n--- Processing Complete ---")
    print(f"Saved {len(clean_df)} mapped locations to {output_file}")

if __name__ == "__main__":
    process_and_geocode_data()
