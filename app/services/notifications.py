import logging
from app import db, mail
from app.models.notification import Notification
from flask_mail import Message
from flask import current_app

logger = logging.getLogger(__name__)

def send_notification(user_id, request_id, notif_type, title, message):
    """
    Store notification record in DB and attempt to dispatch via Email/SMS/Push.
    """
    try:
        # Create DB record
        notif = Notification(
            user_id=user_id,
            request_id=request_id,
            type=notif_type,
            title=title,
            message=message,
            status='sent'
        )
        db.session.add(notif)
        db.session.commit()

        # Dispatch
        if notif_type == 'email':
            send_email_async(user_id, title, message)
        elif notif_type == 'sms':
            send_sms_mock(user_id, message)
        elif notif_type == 'push':
            send_push_mock(user_id, title, message)

        return notif
    except Exception as e:
        logger.error(f"Error creating notification: {e}")
        db.session.rollback()
        return None

def send_email_async(user_id, subject, body):
    """Attempt email sending if MAIL_USERNAME configured"""
    username = current_app.config.get('MAIL_USERNAME')
    if username:
        try:
            from app.models.user import User
            user = User.query.get(user_id)
            if user and user.email:
                msg = Message(subject=subject, recipients=[user.email], body=body)
                mail.send(msg)
                logger.info(f"Email sent to {user.email}")
        except Exception as e:
            logger.error(f"Failed to send email to user {user_id}: {e}")
    else:
        logger.info(f"[MOCK EMAIL] To User #{user_id} | Subject: {subject} | Body: {body[:100]}...")

def send_sms_mock(user_id, message):
    logger.info(f"[MOCK SMS] To User #{user_id} | Message: {message[:100]}...")

def send_push_mock(user_id, title, message):
    logger.info(f"[MOCK PUSH] To User #{user_id} | Title: {title} | Message: {message[:100]}...")

def notify_matching_donors(blood_request, matched_donors):
    """
    Send emergency alert notifications (Email, SMS, Push) to all matched donors.
    """
    notifications_sent = 0
    for donor in matched_donors:
        title = f"EMERGENCY: {blood_request.blood_group} Blood Needed Urgently!"
        msg = (
            f"Emergency Request #{blood_request.id}\n"
            f"Patient: {blood_request.patient_name}\n"
            f"Blood Group: {blood_request.blood_group}\n"
            f"Units: {blood_request.units}\n"
            f"Hospital: {blood_request.hospital_name}, {blood_request.city}\n"
            f"Distance: {donor.get('distance_km', 'N/A')} km\n"
            f"Please respond immediately in LifeLink App!"
        )
        # Create Email notification
        send_notification(donor['user_id'], blood_request.id, 'email', title, msg)
        # Create SMS notification
        send_notification(donor['user_id'], blood_request.id, 'sms', title, msg)
        # Create Push notification
        send_notification(donor['user_id'], blood_request.id, 'push', title, msg)

        notifications_sent += 1

    return notifications_sent
