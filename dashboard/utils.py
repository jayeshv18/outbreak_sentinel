import numpy as np
from sklearn.cluster import DBSCAN

def get_clustered_data(events_list):
    if not events_list:
        return []

    # 1. Extract coordinates from your database records
    coords = np.array([[e['lat'], e['lng']] for e in events_list])
    
    # 2. DBSCAN configuration (Density-Based Spatial Clustering)
    # We are using 500km as the danger radius.
    kms_per_radian = 6371.0088
    epsilon = 100 / kms_per_radian
    
    # 3. Run the Unsupervised Machine Learning model
    # metric='haversine' ensures it calculates distance across a spherical globe, not a flat plane
    db = DBSCAN(eps=epsilon, min_samples=2, algorithm='ball_tree', metric='haversine').fit(np.radians(coords))
    
    # 4. Map the AI's findings back to your data
    for i, event in enumerate(events_list):
        event['cluster_id'] = int(db.labels_[i])
        # A cluster_id of -1 means the AI determined it's an isolated event (Noise)
        # Any other number (0, 1, 2) means it's part of a connected hotspot.
    
    return events_list
