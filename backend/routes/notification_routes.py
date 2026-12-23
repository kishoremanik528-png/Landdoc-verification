from flask import Blueprint, jsonify
from models.application import Application
from models.notification import Notification
from services.notification_service import NotificationService
from utils.auth import can_access_application, get_current_identity, require_auth

notification_bp = Blueprint('notification_routes', __name__)
notif_service = NotificationService()

@notification_bp.route('/api/applications/<application_id>/notifications', methods=['GET'])
@require_auth('APPLICANT', 'OFFICER')
def get_app_notifications(application_id):
    app = Application.query.filter_by(application_id=application_id).first()
    if not app:
        return jsonify({"success": False, "message": "Application not found"}), 404
    if not can_access_application(app):
        return jsonify({"success": False, "message": "You are not authorized to access this application."}), 403

    notifs = notif_service.get_application_notifications(app.id)
    return jsonify({"success": True, "notifications": notifs}), 200

@notification_bp.route('/api/notifications', methods=['GET'])
@require_auth('APPLICANT', 'OFFICER')
def get_all_notifications():
    identity = get_current_identity()
    if identity.get('role') == 'APPLICANT':
        notifs = [
            notification.to_dict()
            for notification in Notification.query.join(Application).filter(
                Application.applicant_id == identity['subject_id']
            ).order_by(Notification.created_at.desc()).limit(50).all()
        ]
    else:
        notifs = notif_service.get_application_notifications()
    return jsonify({"success": True, "notifications": notifs}), 200

@notification_bp.route('/api/notifications/<int:notification_id>/read', methods=['POST'])
@require_auth('APPLICANT', 'OFFICER')
def mark_read(notification_id):
    notification = Notification.query.get(notification_id)
    if not notification:
        return jsonify({"success": False}), 404
    if notification.application_id:
        app = Application.query.get(notification.application_id)
        if not app or not can_access_application(app):
            return jsonify({"success": False, "message": "Not authorized"}), 403
    success = notif_service.mark_as_read(notification_id)
    return jsonify({"success": success}), 200 if success else 404
