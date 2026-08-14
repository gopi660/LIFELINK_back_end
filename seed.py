from app import create_app, db
from app.models.user import User
from app.models.donor import DonorProfile
from app.models.blood_request import BloodRequest
from app.models.notification import Notification, DonorResponse, DonationHistory
from datetime import datetime, date, timedelta

app = create_app()

def seed_database():
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database tables created.")

        # 1. Admin User
        admin = User(
            name="LifeLink Administrator",
            email="admin@lifelink.org",
            phone="+91 98765 00000",
            role="admin",
            is_verified=True
        )
        admin.set_password("admin123")
        db.session.add(admin)

        # 2. Requesters
        requester1 = User(
            name="Ramesh Kumar",
            email="ramesh@gmail.com",
            phone="+91 98765 11111",
            role="user",
            is_verified=True
        )
        requester1.set_password("user123")

        requester2 = User(
            name="Priya Sharma",
            email="priya@gmail.com",
            phone="+91 98765 22222",
            role="user",
            is_verified=True
        )
        requester2.set_password("user123")

        db.session.add_all([requester1, requester2])
        db.session.commit()

        # 3. Sample Donors (Bangalore area)
        sample_donors = [
            {"name": "Dr. Arjun Mehta", "email": "arjun@lifelink.org", "phone": "+91 98765 33333", "bg": "A+", "city": "Bangalore", "address": "Indiranagar, Bangalore", "lat": 12.9784, "lng": 77.6408, "donations": 8},
            {"name": "Vikram Singh", "email": "vikram@lifelink.org", "phone": "+91 98765 44444", "bg": "O-", "city": "Bangalore", "address": "Koramangala, Bangalore", "lat": 12.9352, "lng": 77.6245, "donations": 12},
            {"name": "Sneha Reddy", "email": "sneha@lifelink.org", "phone": "+91 98765 55555", "bg": "B+", "city": "Bangalore", "address": "Whitefield, Bangalore", "lat": 12.9698, "lng": 77.7500, "donations": 5},
            {"name": "Karthik Nair", "email": "karthik@lifelink.org", "phone": "+91 98765 66666", "bg": "O+", "city": "Bangalore", "address": "Jayanagar, Bangalore", "lat": 12.9250, "lng": 77.5938, "donations": 4},
            {"name": "Ananya Roy", "email": "ananya@lifelink.org", "phone": "+91 98765 77777", "bg": "AB+", "city": "Bangalore", "address": "HSR Layout, Bangalore", "lat": 12.9121, "lng": 77.6446, "donations": 3},
            {"name": "Rahul Verma", "email": "rahul@lifelink.org", "phone": "+91 98765 88888", "bg": "A-", "city": "Bangalore", "address": "MG Road, Bangalore", "lat": 12.9756, "lng": 77.6066, "donations": 7},
            {"name": "Divya Patel", "email": "divya@lifelink.org", "phone": "+91 98765 99999", "bg": "B-", "city": "Bangalore", "address": "Hebbal, Bangalore", "lat": 13.0358, "lng": 77.5970, "donations": 2},
            {"name": "Manoj Kumar", "email": "manoj@lifelink.org", "phone": "+91 98111 22233", "bg": "O+", "city": "Bangalore", "address": "Malleshwaram, Bangalore", "lat": 13.0031, "lng": 77.5643, "donations": 10},
            {"name": "Kavita Rao", "email": "kavita@lifelink.org", "phone": "+91 98111 33344", "bg": "A+", "city": "Bangalore", "address": "Electronic City, Bangalore", "lat": 12.8452, "lng": 77.6602, "donations": 6},
            {"name": "Siddharth Das", "email": "siddharth@lifelink.org", "phone": "+91 98111 44455", "bg": "AB-", "city": "Bangalore", "address": "Banashankari, Bangalore", "lat": 12.9255, "lng": 77.5468, "donations": 1}
        ]

        created_donors = []
        for item in sample_donors:
            u = User(
                name=item["name"],
                email=item["email"],
                phone=item["phone"],
                role="donor",
                is_verified=True
            )
            u.set_password("donor123")
            db.session.add(u)
            db.session.commit()

            d = DonorProfile(
                user_id=u.id,
                blood_group=item["bg"],
                age=28,
                gender="Male" if "Arjun" in item["name"] or "Vikram" in item["name"] or "Karthik" in item["name"] or "Rahul" in item["name"] or "Manoj" in item["name"] or "Siddharth" in item["name"] else "Female",
                latitude=item["lat"],
                longitude=item["lng"],
                city=item["city"],
                address=item["address"],
                availability=True,
                verified=True,
                last_donation_date=date.today() - timedelta(days=60),
                total_donations=item["donations"]
            )
            db.session.add(d)
            created_donors.append(d)
        
        db.session.commit()

        # 4. Sample Emergency Requests
        req1 = BloodRequest(
            patient_name="Ramesh Kumar (Self)",
            blood_group="B+",
            units=2,
            hospital_name="Apollo Hospital, Bannerghatta Road",
            hospital_address="154, Bannerghatta Main Rd, Bangalore",
            city="Bangalore",
            latitude=12.8950,
            longitude=77.5980,
            emergency_level="Critical",
            status="15 Donors Notified",
            contact_number="+91 98765 11111",
            required_before="Immediate (Within 4 hours)",
            additional_notes="Urgent surgery scheduled. Platelet requirement.",
            requested_by=requester1.id
        )

        req2 = BloodRequest(
            patient_name="Sunita Sharma",
            blood_group="A+",
            units=1,
            hospital_name="Fortis Hospital, Cunningham Road",
            hospital_address="14, Cunningham Rd, Vasanth Nagar, Bangalore",
            city="Bangalore",
            latitude=12.9863,
            longitude=77.5960,
            emergency_level="High",
            status="3 Donors Accepted",
            contact_number="+91 98765 22222",
            required_before="Today 6:00 PM",
            additional_notes="Dengue fever patient. Low blood count.",
            requested_by=requester2.id
        )

        req3 = BloodRequest(
            patient_name="Vijay Menon",
            blood_group="O-",
            units=3,
            hospital_name="Manipal Hospital, HAL Old Airport Road",
            hospital_address="98, Rustam Bagh Layout, Bangalore",
            city="Bangalore",
            latitude=12.9580,
            longitude=77.6490,
            emergency_level="Critical",
            status="Blood Arranged",
            contact_number="+91 98765 33333",
            required_before="Completed",
            additional_notes="Emergency trauma center requirement.",
            requested_by=requester1.id
        )

        db.session.add_all([req1, req2, req3])
        db.session.commit()

        # 5. Donor Responses
        resp1 = DonorResponse(
            donor_id=created_donors[2].id, # Sneha Reddy (B+)
            request_id=req1.id,
            response="Accepted",
            notes="I am nearby Whitefield, I can reach Apollo Hospital within 30 minutes!"
        )

        resp2 = DonorResponse(
            donor_id=created_donors[0].id, # Dr. Arjun Mehta (A+)
            request_id=req2.id,
            response="Accepted",
            notes="On my way to Fortis hospital now."
        )

        resp3 = DonorResponse(
            donor_id=created_donors[1].id, # Vikram Singh (O-)
            request_id=req3.id,
            response="Accepted",
            notes="Donated 1 unit at Manipal Hospital."
        )

        db.session.add_all([resp1, resp2, resp3])
        db.session.commit()

        print("Database successfully seeded with realistic LifeLink data!")

if __name__ == '__main__':
    seed_database()
