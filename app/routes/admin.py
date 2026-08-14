from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.donor import DonorProfile
from app.models.blood_request import BloodRequest
from app.models.notification import Notification, DonorResponse, DonationHistory
import csv
import io

admin_bp = Blueprint('admin', __name__)

def is_admin(user_id):
    user = User.query.get(user_id)
    return user and (user.role == 'admin' or user.email == 'admin@lifelink.org')

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    role = request.args.get('role')
    query = User.query
    if role:
        query = query.filter_by(role=role)

    users = query.order_by(User.created_at.desc()).all()
    return jsonify({'users': [u.to_dict() for u in users], 'count': len(users)}), 200


@admin_bp.route('/users/<int:target_user_id>/verify', methods=['PUT'])
@jwt_required()
def verify_donor_account(target_user_id):
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    user = User.query.get_or_404(target_user_id)
    user.is_verified = True
    if user.donor_profile:
        user.donor_profile.verified = True
    db.session.commit()
    return jsonify({'message': f"User {user.name} verified successfully", 'user': user.to_dict()}), 200


@admin_bp.route('/users/<int:target_user_id>/block', methods=['PUT'])
@jwt_required()
def toggle_block_user(target_user_id):
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    user = User.query.get_or_404(target_user_id)
    user.is_blocked = not user.is_blocked
    db.session.commit()
    status_str = "blocked" if user.is_blocked else "unblocked"
    return jsonify({'message': f"User {user.name} has been {status_str}", 'user': user.to_dict()}), 200


@admin_bp.route('/users/<int:target_user_id>', methods=['DELETE'])
@jwt_required()
def remove_fake_user(target_user_id):
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    user = User.query.get_or_404(target_user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'Account removed successfully'}), 200


@admin_bp.route('/analytics', methods=['GET'])
@jwt_required()
def get_admin_analytics():
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    total_users = User.query.count()
    total_donors = DonorProfile.query.count()
    available_donors = DonorProfile.query.filter_by(availability=True).count()
    verified_donors = DonorProfile.query.filter_by(verified=True).count()
    
    total_requests = BloodRequest.query.count()
    completed_requests = BloodRequest.query.filter(BloodRequest.status.in_(['Completed', 'Blood Arranged'])).count()
    active_requests = BloodRequest.query.filter(~BloodRequest.status.in_(['Completed', 'Cancelled'])).count()

    # Blood group breakdown
    bg_distribution = {}
    for bg in ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']:
        bg_distribution[bg] = DonorProfile.query.filter_by(blood_group=bg).count()

    return jsonify({
        'overview': {
            'total_users': total_users,
            'total_donors': total_donors,
            'available_donors': available_donors,
            'verified_donors': verified_donors,
            'total_requests': total_requests,
            'completed_requests': completed_requests,
            'active_requests': active_requests,
            'success_rate_percent': round((completed_requests / total_requests * 100), 1) if total_requests > 0 else 0
        },
        'blood_group_distribution': bg_distribution
    }), 200


@admin_bp.route('/export', methods=['GET'])
@jwt_required()
def export_data():
    user_id = int(get_jwt_identity())
    if not is_admin(user_id):
        return jsonify({'error': 'Admin access required'}), 403

    export_type = request.args.get('type', 'users')
    output = io.StringIO()

    if export_type == 'donors':
        writer = csv.writer(output)
        writer.writerow(['ID', 'Name', 'Email', 'Phone', 'Blood Group', 'City', 'Availability', 'Verified', 'Donations'])
        donors = DonorProfile.query.all()
        for d in donors:
            writer.writerow([
                d.id, d.user.name, d.user.email, d.user.phone, d.blood_group,
                d.city, 'Yes' if d.availability else 'No', 'Yes' if d.verified else 'No', d.total_donations
            ])
    else:
        writer = csv.writer(output)
        writer.writerow(['ID', 'Patient Name', 'Blood Group', 'Units', 'Hospital', 'City', 'Emergency Level', 'Status', 'Date'])
        reqs = BloodRequest.query.all()
        for r in reqs:
            writer.writerow([
                r.id, r.patient_name, r.blood_group, r.units, r.hospital_name,
                r.city, r.emergency_level, r.status, r.created_at
            ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=lifelink_{export_type}_export.csv"}
    )
