from datetime import datetime
from app import db

class BloodRequest(db.Model):
    __tablename__ = 'blood_requests'

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(120), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, nullable=False, default=1)
    hospital_name = db.Column(db.String(255), nullable=False)
    hospital_address = db.Column(db.String(255), nullable=True)
    city = db.Column(db.String(100), nullable=False, default='Bangalore')
    latitude = db.Column(db.Float, nullable=False, default=12.9716)
    longitude = db.Column(db.Float, nullable=False, default=77.5946)
    emergency_level = db.Column(db.String(20), default='High')  # Critical, High, Normal
    status = db.Column(db.String(30), default='Searching')     # Searching, Donors Notified, Accepted, Arranged, Completed, Cancelled
    contact_number = db.Column(db.String(20), nullable=False)
    required_before = db.Column(db.String(50), nullable=True)
    additional_notes = db.Column(db.Text, nullable=True)
    requested_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    responses = db.relationship('DonorResponse', backref='request', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        accepted_responses = [r for r in self.responses if r.response == 'Accepted']
        return {
            'id': self.id,
            'patient_name': self.patient_name,
            'blood_group': self.blood_group,
            'units': self.units,
            'hospital_name': self.hospital_name,
            'hospital_address': self.hospital_address,
            'city': self.city,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'emergency_level': self.emergency_level,
            'status': self.status,
            'contact_number': self.contact_number,
            'required_before': self.required_before,
            'additional_notes': self.additional_notes,
            'requested_by': self.requested_by,
            'requester_name': self.requester.name if self.requester else 'Unknown',
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'accepted_count': len(accepted_responses),
            'accepted_donor_ids': [r.donor_id for r in accepted_responses],
            'accepted_user_ids': [r.donor.user_id for r in accepted_responses if r.donor],
            'total_responses_count': self.responses.count()
        }
