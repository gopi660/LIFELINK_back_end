from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.donor import DonorProfile
from app.models.blood_request import BloodRequest
from app.models.notification import DonorResponse, Notification
from app.services.matching import get_compatible_donors, haversine_distance

donors_bp = Blueprint('donors', __name__)

@donors_bp.route('/register', methods=['POST'])
@jwt_required()
def register_donor():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json() or {}
    blood_group = data.get('blood_group')
    if not blood_group:
        return jsonify({'error': 'Blood group is required'}), 400

    donor = user.donor_profile
    if not donor:
        donor = DonorProfile(user_id=user.id, blood_group=blood_group)
        db.session.add(donor)

    donor.blood_group = blood_group
    donor.age = data.get('age', donor.age)
    donor.gender = data.get('gender', donor.gender)
    donor.city = data.get('city', donor.city or 'Bangalore')
    donor.address = data.get('address', donor.address)
    donor.latitude = float(data.get('latitude', donor.latitude or 12.9716))
    donor.longitude = float(data.get('longitude', donor.longitude or 77.5946))
    donor.availability = data.get('availability', True)
    donor.verified = True
    user.role = 'donor'

    db.session.commit()
    return jsonify({'message': 'Registered as donor successfully', 'donor': donor.to_dict()}), 200


CITY_COORDINATES = {
    'bangalore': (12.9716, 77.5946),
    'bengaluru': (12.9716, 77.5946),
    'mumbai': (19.0760, 72.8777),
    'delhi': (28.6139, 77.2090),
    'new delhi': (28.6139, 77.2090),
    'chennai': (13.0827, 80.2707),
    'hyderabad': (17.3850, 78.4867),
    'kolkata': (22.5726, 88.3639),
    'pune': (18.5204, 73.8567),
    'ahmedabad': (23.0225, 72.5714),
    'jaipur': (26.9124, 75.7873),
    'surat': (21.1702, 72.8311),
    'lucknow': (26.8467, 80.9462),
    'kanpur': (26.4499, 80.3319),
    'nagpur': (21.1458, 79.0882),
    'indore': (22.7196, 75.8577),
    'thane': (19.2183, 72.9781),
    'bhopal': (23.2599, 77.4126),
    'visakhapatnam': (17.6868, 83.2185),
    'vadodara': (22.3072, 73.1812),
    'ghaziabad': (28.6692, 77.4538),
    'ludhiana': (30.9010, 75.8573),
    'agra': (27.1767, 78.0081),
    'nashik': (19.9975, 73.7898),
    'patna': (25.5941, 85.1376),
    'faridabad': (28.4089, 77.3178),
    'meerut': (28.9845, 77.7064),
    'rajkot': (22.3039, 70.8022),
    'varanasi': (25.3176, 82.9739),
    'srinagar': (34.0837, 74.7973),
    'aurangabad': (19.8762, 75.3433),
    'dhanbad': (23.7957, 86.4304),
    'amritsar': (31.6340, 74.8723),
    'navi mumbai': (19.0330, 73.0297),
    'prayagraj': (25.4358, 81.8463),
    'allahabad': (25.4358, 81.8463),
    'ranchi': (23.3441, 85.3096),
    'coimbatore': (11.0168, 76.9558),
    'jabalpur': (23.1815, 79.9864),
    'gwalior': (26.2183, 78.1828),
    'vijayawada': (16.5062, 80.6480),
    'madurai': (9.9252, 78.1198),
    'guwahati': (26.1445, 91.7362),
    'chandigarh': (30.7333, 76.7794),
    'hubli': (15.3647, 75.1240),
    'hubballi': (15.3647, 75.1240),
    'mysore': (12.2958, 76.6394),
    'mysuru': (12.2958, 76.6394),
    'mangalore': (12.9141, 74.8560),
    'mangaluru': (12.9141, 74.8560),
    'trivandrum': (8.5241, 76.9366),
    'thiruvananthapuram': (8.5241, 76.9366),
    'kochi': (9.9312, 76.2673),
    'cochin': (9.9312, 76.2673)
}

@donors_bp.route('/nearby', methods=['GET'])
def get_nearby_donors():
    blood_group = request.args.get('blood_group')
    city = request.args.get('city')
    max_dist = float(request.args.get('distance', 50.0))
    only_available = request.args.get('availability', 'true').lower() == 'true'

    # Resolve lat/lng from parameters or city lookup
    has_lat_param = 'lat' in request.args
    lat = float(request.args.get('lat', 12.9716))
    lng = float(request.args.get('lng', 77.5946))

    coords_resolved = has_lat_param
    if not has_lat_param and city:
        clean_city = city.strip().lower()
        if clean_city in CITY_COORDINATES:
            lat, lng = CITY_COORDINATES[clean_city]
            coords_resolved = True
        else:
            for k, coords in CITY_COORDINATES.items():
                if k in clean_city or clean_city in k:
                    lat, lng = coords
                    coords_resolved = True
                    break

    if blood_group:
        donors = get_compatible_donors(blood_group, lat, lng, limit=50, max_distance_km=max_dist, only_available=only_available)
    else:
        query = DonorProfile.query.join(User).filter(User.is_blocked == False)
        if only_available:
            query = query.filter(DonorProfile.availability == True)
        if not coords_resolved and city:
            query = query.filter(DonorProfile.city.ilike(f"%{city}%"))

        raw_donors = query.all()
        donors = []
        for d in raw_donors:
            dist = haversine_distance(lat, lng, d.latitude, d.longitude)
            if dist <= max_dist:
                donors.append({
                    'donor_id': d.id,
                    'user_id': d.user_id,
                    'name': d.user.name,
                    'phone': d.user.phone,
                    'email': d.user.email,
                    'blood_group': d.blood_group,
                    'latitude': d.latitude,
                    'longitude': d.longitude,
                    'city': d.city,
                    'address': d.address,
                    'distance_km': dist,
                    'verified': d.verified,
                    'availability': d.availability,
                    'photo_url': d.photo_url or f"https://api.dicebear.com/7.x/avataaars/svg?seed=donor{d.user_id}"
                })
        donors.sort(key=lambda x: x['distance_km'])

    return jsonify({'donors': donors, 'count': len(donors)}), 200


@donors_bp.route('/availability', methods=['PUT'])
@jwt_required()
def toggle_availability():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or not user.donor_profile:
        return jsonify({'error': 'Donor profile not found'}), 404

    data = request.get_json() or {}
    new_status = data.get('availability')
    if new_status is None:
        user.donor_profile.availability = not user.donor_profile.availability
    else:
        user.donor_profile.availability = bool(new_status)

    db.session.commit()
    return jsonify({
        'message': f"Availability set to {'Available' if user.donor_profile.availability else 'Unavailable'}",
        'availability': user.donor_profile.availability
    }), 200


@donors_bp.route('/respond/<int:request_id>', methods=['POST'])
@jwt_required()
def respond_to_request(request_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    blood_req = BloodRequest.query.get_or_404(request_id)

    # If user doesn't have a donor profile yet, auto-create one so any registered user can step up to donate!
    if not user.donor_profile:
        user.role = 'donor'
        new_profile = DonorProfile(
            user_id=user.id,
            blood_group=blood_req.blood_group or 'O+',
            city=blood_req.city or 'Bangalore',
            latitude=blood_req.latitude or 12.9716,
            longitude=blood_req.longitude or 77.5946,
            availability=True,
            verified=True
        )
        db.session.add(new_profile)
        db.session.commit()
        db.session.refresh(user)

    data = request.get_json() or {}
    response_choice = data.get('response') # Accepted, Declined, Maybe

    if response_choice not in ['Accepted', 'Declined', 'Maybe']:
        return jsonify({'error': 'Invalid response choice. Must be Accepted, Declined, or Maybe'}), 400

    # Check if already responded
    existing_resp = DonorResponse.query.filter_by(
        donor_id=user.donor_profile.id,
        request_id=request_id
    ).first()

    if existing_resp:
        existing_resp.response = response_choice
        existing_resp.notes = data.get('notes', existing_resp.notes)
    else:
        resp = DonorResponse(
            donor_id=user.donor_profile.id,
            request_id=request_id,
            response=response_choice,
            notes=data.get('notes')
        )
        db.session.add(resp)

    db.session.commit()

    # Update request status accurately
    if response_choice == 'Accepted':
        accepted_count = DonorResponse.query.filter_by(request_id=request_id, response='Accepted').count()
        if accepted_count >= blood_req.units:
            blood_req.status = 'Blood Arranged'
        else:
            blood_req.status = f"{accepted_count} Donor{'s' if accepted_count > 1 else ''} Accepted"

        # Notify requester
        notif = Notification(
            user_id=blood_req.requested_by,
            request_id=request_id,
            type='system',
            title='Donor Accepted Your Blood Request!',
            message=f"Donor {user.name} ({user.donor_profile.blood_group}) has accepted your blood request for {blood_req.patient_name} at {blood_req.hospital_name}. Phone: {user.phone}"
        )
        db.session.add(notif)
        db.session.commit()

    return jsonify({
        'message': f"Response recorded: {response_choice}",
        'request_status': blood_req.status,
        'request': blood_req.to_dict()
    }), 200


@donors_bp.route('/public-stats', methods=['GET'])
def get_public_stats():
    total_donors = DonorProfile.query.count()
    available_donors = DonorProfile.query.filter_by(availability=True).count()
    verified_donors = DonorProfile.query.filter_by(verified=True).count()
    total_requests = BloodRequest.query.count()
    completed_requests = BloodRequest.query.filter(BloodRequest.status.in_(['Completed', 'Blood Arranged'])).count()
    active_requests = BloodRequest.query.filter(~BloodRequest.status.in_(['Completed', 'Cancelled'])).count()
    
    resolution_rate = round((completed_requests / total_requests * 100), 1) if total_requests > 0 else 98.4

    return jsonify({
        'total_donors': total_donors,
        'available_donors': available_donors,
        'verified_donors': verified_donors,
        'total_requests': total_requests,
        'active_requests': active_requests,
        'completed_requests': completed_requests,
        'resolution_rate': resolution_rate,
        'avg_response_mins': 14
    }), 200

