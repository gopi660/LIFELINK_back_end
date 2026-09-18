import math
from app.models.donor import DonorProfile
from app.models.user import User

# Blood Compatibility Matrix (Key: Recipient Blood Group -> Value: List of Compatible Donor Blood Groups)
COMPATIBILITY_MATRIX = {
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'A-': ['A-', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'B-': ['B-', 'O-'],
    'AB+': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
    'AB-': ['AB-', 'A-', 'B-', 'O-'],
    'O+': ['O+', 'O-'],
    'O-': ['O-']
}

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees) -> returns km
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return round(c * r, 2)

def get_compatible_donors(patient_blood_group, latitude, longitude, limit=20, max_distance_km=50.0, only_available=True):
    """
    Find available, verified, unblocked donors compatible with recipient's blood group.
    Calculate distance, sort by distance, and return top 'limit' donors.
    """
    compatible_groups = COMPATIBILITY_MATRIX.get(patient_blood_group.upper(), [patient_blood_group])
    
    # Query donors with compatible blood group
    query = DonorProfile.query.join(User).filter(
        DonorProfile.blood_group.in_(compatible_groups),
        User.is_blocked == False
    )
    if only_available:
        query = query.filter(DonorProfile.availability == True)
        
    donors = query.all()

    matched_donors = []
    for donor in donors:
        distance = haversine_distance(latitude, longitude, donor.latitude, donor.longitude)
        if distance <= max_distance_km:
            matched_donors.append({
                'donor_id': donor.id,
                'user_id': donor.user_id,
                'name': donor.user.name,
                'phone': donor.user.phone,
                'email': donor.user.email,
                'blood_group': donor.blood_group,
                'latitude': donor.latitude,
                'longitude': donor.longitude,
                'city': donor.city,
                'address': donor.address,
                'distance_km': distance,
                'verified': donor.verified,
                'availability': donor.availability,
                'photo_url': donor.photo_url or f"https://api.dicebear.com/7.x/avataaars/svg?seed=donor{donor.user_id}"
            })

    # Sort by distance
    matched_donors.sort(key=lambda x: x['distance_km'])
    
    return matched_donors[:limit]
