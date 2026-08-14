from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.blood_request import BloodRequest
from app.models.donor import DonorProfile
from app.services.matching import get_compatible_donors
from app.services.notifications import notify_matching_donors

requests_bp = Blueprint('requests', __name__)

@requests_bp.route('', methods=['POST'])
@jwt_required()
def create_blood_request():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    patient_name = data.get('patient_name')
    blood_group = data.get('blood_group')
    units = int(data.get('units', 1))
    hospital_name = data.get('hospital_name')
    contact_number = data.get('contact_number')

    if not patient_name or not blood_group or not hospital_name or not contact_number:
        return jsonify({'error': 'Patient name, blood group, hospital name, and contact number are required'}), 400

    latitude = float(data.get('latitude', 12.9716))
    longitude = float(data.get('longitude', 77.5946))

    blood_req = BloodRequest(
        patient_name=patient_name,
        blood_group=blood_group,
        units=units,
        hospital_name=hospital_name,
        hospital_address=data.get('hospital_address'),
        city=data.get('city', 'Bangalore'),
        latitude=latitude,
        longitude=longitude,
        emergency_level=data.get('emergency_level', 'High'),
        status='Searching',
        contact_number=contact_number,
        required_before=data.get('required_before'),
        additional_notes=data.get('additional_notes'),
        requested_by=user_id
    )

    db.session.add(blood_req)
    db.session.commit()

    # Automatic Donor Matching System
    matched_donors = get_compatible_donors(blood_group, latitude, longitude, limit=20)
    
    notified_count = 0
    if matched_donors:
        blood_req.status = f"{len(matched_donors)} Donors Notified"
        db.session.commit()
        notified_count = notify_matching_donors(blood_req, matched_donors)

    return jsonify({
        'message': 'Emergency blood request posted successfully',
        'request': blood_req.to_dict(),
        'notified_donors_count': len(matched_donors),
        'matched_donors': matched_donors
    }), 201


@requests_bp.route('', methods=['GET'])
def get_blood_requests():
    blood_group = request.args.get('blood_group')
    city = request.args.get('city')
    status = request.args.get('status')
    emergency_level = request.args.get('emergency_level')
    my_requests = request.args.get('my_requests', 'false').lower() == 'true'
    user_id = request.args.get('user_id')

    query = BloodRequest.query

    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter(BloodRequest.city.ilike(f"%{city}%"))
    if status:
        query = query.filter_by(status=status)
    if emergency_level:
        query = query.filter_by(emergency_level=emergency_level)
    if my_requests and user_id:
        query = query.filter_by(requested_by=int(user_id))

    requests_list = query.order_by(BloodRequest.created_at.desc()).all()
    return jsonify({
        'requests': [r.to_dict() for r in requests_list],
        'count': len(requests_list)
    }), 200


@requests_bp.route('/<int:request_id>', methods=['GET'])
def get_request_details(request_id):
    blood_req = BloodRequest.query.get_or_404(request_id)
    req_dict = blood_req.to_dict()
    req_dict['responses'] = [resp.to_dict() for resp in blood_req.responses]
    return jsonify({'request': req_dict}), 200


@requests_bp.route('/<int:request_id>', methods=['PUT'])
@jwt_required()
def update_request_status(request_id):
    user_id = int(get_jwt_identity())
    blood_req = BloodRequest.query.get_or_404(request_id)
    user = User.query.get(user_id)

    if blood_req.requested_by != user_id and user.role != 'admin':
        return jsonify({'error': 'Unauthorized to update this request'}), 403

    data = request.get_json() or {}
    new_status = data.get('status')
    if new_status:
        blood_req.status = new_status

    if data.get('hospital_name'): blood_req.hospital_name = data['hospital_name']
    if data.get('units'): blood_req.units = int(data['units'])

    db.session.commit()
    return jsonify({'message': 'Blood request updated successfully', 'request': blood_req.to_dict()}), 200


@requests_bp.route('/<int:request_id>', methods=['DELETE'])
@jwt_required()
def delete_request(request_id):
    user_id = int(get_jwt_identity())
    blood_req = BloodRequest.query.get_or_404(request_id)
    user = User.query.get(user_id)

    if blood_req.requested_by != user_id and user.role != 'admin':
        return jsonify({'error': 'Unauthorized to delete this request'}), 403

    db.session.delete(blood_req)
    db.session.commit()
    return jsonify({'message': 'Blood request deleted successfully'}), 200
