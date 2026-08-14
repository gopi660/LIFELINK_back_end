from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.donor import DonorProfile

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    role = data.get('role', 'user')
    is_donor = data.get('register_as_donor', False)

    if not name or not email or not phone or not password:
        return jsonify({'error': 'Name, email, phone, and password are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email is already registered'}), 409

    if User.query.filter_by(phone=phone).first():
        return jsonify({'error': 'Phone number is already registered'}), 409

    user = User(
        name=name,
        email=email,
        phone=phone,
        role='donor' if is_donor else role,
        is_verified=True
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    # If registering as donor, create default donor profile
    if is_donor or data.get('blood_group'):
        donor_profile = DonorProfile(
            user_id=user.id,
            blood_group=data.get('blood_group', 'O+'),
            age=data.get('age'),
            gender=data.get('gender'),
            city=data.get('city', 'Bangalore'),
            address=data.get('address'),
            latitude=float(data.get('latitude', 12.9716)),
            longitude=float(data.get('longitude', 77.5946)),
            availability=True,
            verified=True
        )
        db.session.add(donor_profile)
        db.session.commit()

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'message': 'Registration successful',
        'access_token': access_token,
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401

    if user.is_blocked:
        return jsonify({'error': 'Your account has been suspended by administrator'}), 403

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/verify-email', methods=['POST'])
def verify_email():
    data = request.get_json() or {}
    email = data.get('email')
    user = User.query.filter_by(email=email).first()
    if user:
        user.is_verified = True
        db.session.commit()
        return jsonify({'message': 'Email verified successfully'}), 200
    return jsonify({'error': 'User not found'}), 404


@auth_bp.route('/verify-phone', methods=['POST'])
def verify_phone():
    data = request.get_json() or {}
    phone = data.get('phone')
    otp = data.get('otp', '123456') # Default mock OTP
    if otp == '123456':
        user = User.query.filter_by(phone=phone).first()
        if user:
            user.is_verified = True
            db.session.commit()
            return jsonify({'message': 'Phone verified successfully with OTP'}), 200
    return jsonify({'error': 'Invalid OTP code'}), 400


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email')
    user = User.query.filter_by(email=email).first()
    if user:
        return jsonify({'message': 'Password reset link sent to your email (Mock)'}), 200
    return jsonify({'error': 'Email not registered'}), 404


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'user': user.to_dict()}), 200


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json() or {}
    user.name = data.get('name', user.name)
    user.phone = data.get('phone', user.phone)

    # Update or create donor profile
    if 'blood_group' in data or 'availability' in data or 'city' in data or 'latitude' in data:
        if not user.donor_profile:
            donor_profile = DonorProfile(user_id=user.id, blood_group=data.get('blood_group', 'O+'))
            db.session.add(donor_profile)
        else:
            donor_profile = user.donor_profile

        if 'blood_group' in data: donor_profile.blood_group = data['blood_group']
        if 'availability' in data: donor_profile.availability = data['availability']
        if 'city' in data: donor_profile.city = data['city']
        if 'address' in data: donor_profile.address = data['address']
        if 'age' in data: donor_profile.age = int(data['age'])
        if 'gender' in data: donor_profile.gender = data['gender']
        if 'latitude' in data: donor_profile.latitude = float(data['latitude'])
        if 'longitude' in data: donor_profile.longitude = float(data['longitude'])
        user.role = 'donor'

    db.session.commit()
    return jsonify({'message': 'Profile updated successfully', 'user': user.to_dict()}), 200
