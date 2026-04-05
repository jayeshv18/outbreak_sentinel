import json
from django.shortcuts import render
from .models import OutbreakEvent
from .utils import get_clustered_data  # or from .clustering import cluster_outbreaks

def map_dashboard(request):
    # 1. Fetch ALL records from the database as a list of dictionaries
    raw_events = list(OutbreakEvent.objects.values('headline', 'location', 'lat', 'lng', 'keywords'))
    
    # 2. Pass the list through your Clustering/ML logic
    # This adds the 'cluster_id' to each dictionary in the list
    clustered_data = get_clustered_data(raw_events) 
    
    # 3. Pass the full list to the template
    return render(request, 'dashboard/index.html', {
        'map_data_json': clustered_data  # Django's json_script in the template handles the rest
    })
