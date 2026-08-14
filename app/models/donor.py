from datetime import datetime
from app import db

class DonorProfile(db.Model):
    __tablename__ = 'donor_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)  # A+, A-, B+, B-, AB+, AB-, O+, O-
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    latitude = db.Column(db.Float, nullable=False, default=12.9716)   # Default Bangalore coords for demo
    longitude = db.Column(db.Float, nullable=False, default=77.5946)
    city = db.Column(db.String(100), nullable=False, default='Bangalore')
    address = db.Column(db.String(255), nullable=True)
    availability = db.Column(db.Boolean, default=True)
    verified = db.Column(db.Boolean, default=False)
    last_donation_date = db.Column(db.Date, nullable=True)
    photo_url = db.Column(db.String(255), nullable=True)
    total_donations = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    donation_history = db.relationship('DonationHistory', backref='donor', lazy='dynamic', cascade='all, delete-orphan')
    responses = db.relationship('DonorResponse', backref='donor', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'blood_group': self.blood_group,
            'age': self.age,
            'gender': self.gender,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'city': self.city,
            'address': self.address,
            'availability': self.availability,
            'verified': self.verified,
            'last_donation_date': self.last_donation_date.isoformat() if self.last_donation_date else None,
            'photo_url': self.photo_url or f"https://api.dicebear.com/7.x/avataaars/svg?seed=donor{self.user_id}",
            'total_donations': self.total_donations,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
