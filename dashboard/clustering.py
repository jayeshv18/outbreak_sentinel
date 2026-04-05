import numpy as np
from sklearn.cluster import DBSCAN
from .models import OutbreakEvent  # Assuming your model name

def cluster_outbreaks(epsilon_km=500, min_samples=2):
    events = Outbreak.objects.all()
    """
    Groups coordinates into clusters.
    epsilon_km: Max distance between two samples for one to be considered as in the neighborhood of the other.
    """
    # 1. Get all coordinates from your DB
    events = OutbreakEvent.objects.all()
    if not events:
        return []

    coords = np.array([[e.lat, e.lng] for e in events])

    # 2. Convert km to radians for use with haversine metric
    kms_per_radian = 6371.0088
    epsilon = epsilon_km / kms_per_radian

    # 3. Run DBSCAN
    db = DBSCAN(eps=epsilon, min_samples=min_samples, algorithm='ball_tree', metric='haversine').fit(np.radians(coords))
    
    cluster_labels = db.labels_
    num_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
    
    # 4. Process results to send back to the Dashboard
    results = []
    for i, event in enumerate(events):
        results.append({
            'headline': event.headline,
            'lat': event.lat,
            'lng': event.lng,
            'cluster_id': int(cluster_labels[i]), # -1 means 'Noise' or isolated case
            'is_hotspot': cluster_labels[i] != -1
        })
        
    return results
