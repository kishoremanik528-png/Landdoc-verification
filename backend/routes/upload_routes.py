from flask import Blueprint, request, jsonify, current_app
from services.document_service import DocumentService
from utils.auth import can_access_application, require_auth
from utils.file_utils import ALLOWED_DOCUMENT_TYPES, allowed_file
from models.application import Application

upload_bp = Blueprint('upload_routes', __name__)
doc_service = DocumentService()

@upload_bp.route('/api/applications/<application_id>/documents', methods=['POST'])
@require_auth('APPLICANT', 'OFFICER')
def upload_document(application_id):
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "No file uploaded"}), 400

    file = request.files['file']
    doc_type = request.form.get('document_type', 'PATTA')
    doc_type = str(doc_type).strip().upper()

    application = Application.query.filter_by(application_id=application_id).first()
    if not application:
        return jsonify({"success": False, "message": "Application not found"}), 404
    if not can_access_application(application):
        return jsonify({"success": False, "message": "You are not authorized to access this application."}), 403

    if file.filename == '':
        return jsonify({"success": False, "message": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"success": False, "message": "Unsupported file format. Please upload PDF, JPG, JPEG, or PNG."}), 400
    if doc_type not in ALLOWED_DOCUMENT_TYPES:
        return jsonify({"success": False, "message": "Unsupported document category."}), 400

    doc_dict, error = doc_service.add_document_to_application(
        application_id,
        file,
        doc_type,
        current_app.config['UPLOAD_FOLDER'],
        current_app.config['MAX_CONTENT_LENGTH'],
    )

    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({"success": True, "document": doc_dict}), 201
