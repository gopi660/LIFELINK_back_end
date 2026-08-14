from datetime import datetime
from app import db

class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id'), nullable=True)
    type = db.Column(db.String(20), default='email')  # email, sms, push, system
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='sent')  # sent, failed, read
    is_read = db.Column(db.Boolean, default=False)
    sent_time = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'request_id': self.request_id,
            'type': self.type,
            'title': self.title,
            'message': self.message,
            'status': self.status,
            'is_read': self.is_read,
            'sent_time': self.sent_time.isoformat() if self.sent_time else None
        }


class DonorResponse(db.Model):
    __tablename__ = 'donor_responses'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donor_profiles.id'), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id'), nullable=False)
    response = db.Column(db.String(20), nullable=False)  # Accepted, Declined, Maybe
    notes = db.Column(db.String(255), nullable=True)
    responded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'donor_id': self.donor_id,
            'donor_name': self.donor.user.name if self.donor and self.donor.user else 'Anonymous Donor',
            'donor_phone': self.donor.user.phone if self.donor and self.donor.user else '',
            'donor_blood_group': self.donor.blood_group if self.donor else '',
            'request_id': self.request_id,
            'response': self.response,
            'notes': self.notes,
            'responded_at': self.responded_at.isoformat() if self.responded_at else None
        }


class DonationHistory(db.Model):
    __tablename__ = 'donation_histories'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donor_profiles.id'), nullable=False)
    hospital = db.Column(db.String(255), nullable=False)
    date = db.Column(db.Date, nullable=False)
    units = db.Column(db.Integer, default=1)
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'donor_id': self.donor_id,
            'hospital': self.hospital,
            'date': self.date.isoformat() if self.date else None,
            'units': self.units,
            'notes': self.notes
        }
