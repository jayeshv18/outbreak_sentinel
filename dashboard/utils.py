import numpy as np
from sklearn.cluster import DBSCAN

def get_clustered_data(events_list):
    if not events_list:
        return []

    # Extract coordinates
    coords = np.array([[e['lat'], e['lng']] for e in events_list])
    
    # DBSCAN settings: ~500km radius, min 2 points to form a cluster
    kms_per_radian = 6371.0088
    epsilon = 500 / kms_per_radian
    
    # Run clustering using Haversine (great-circle) distance
    db = DBSCAN(eps=epsilon, min_samples=2, algorithm='ball_tree', metric='haversine').fit(np.radians(coords))
    
    # Map clusters back to the data
    for i, event in enumerate(events_list):
        event['cluster_id'] = int(db.labels_[i])
        # If cluster_id is -1, it's an isolated 'noise' point
    
    return events_list
